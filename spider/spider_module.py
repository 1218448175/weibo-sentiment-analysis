"""
    数据抓取、大模型情感分析与持久化 流水线模块
"""

import os
import traceback
import pandas as pd
from sqlalchemy import create_engine, text, VARCHAR

import config

# 导入爬虫模块
from spider.article_spider import start as articleSpiderStart
from spider.comment_spider import start as commentSpiderStart

from llm.weibo_train import check_data_batch

# 数据库连接配置 (统一从 config 读取)
engine = create_engine(config.DB_URL)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def dataClean(df):
    """
    数据清洗逻辑：去除空行、重复行及格式化
    """
    if df is None or df.empty:
        return df

    # 1. 去除所有字段全为空的行
    df.dropna(how='all', inplace=True)

    # 2. 确保时间字段格式统一
    if 'created_at' in df.columns:
        df['created_at'] = pd.to_datetime(df['created_at'], errors='coerce')

    return df


def saveToDbWithLLM():
    """
    持久化到数据库 (包含大模型批量情感分析)：
    逻辑：读取CSV -> 清洗 -> 大模型Batch推理 -> 写入临时表 -> SQL增量同步到正式表 -> 删除临时表
    """
    # 增加 text_col 用于指定需要进行情感分析的文本列名
    configs = [
        {'csv': os.path.join(BASE_DIR, 'spider', 'articles_data.csv'), 'table': 't_article', 'subset': 'id',
         'text_col': 'text_raw'},
        {'csv': os.path.join(BASE_DIR, 'spider', 'comments_data.csv'), 'table': 't_comment', 'subset': 'id',
         'text_col': 'text'}
    ]

    for cfg in configs:
        csv_path = cfg['csv']
        table_name = cfg['table']
        text_col = cfg['text_col']

        if not os.path.exists(csv_path):
            print(f"[-] 找不到文件 {csv_path}，跳过该表。")
            continue

        try:
            # 1. 读取 CSV
            new_df = pd.read_csv(
                csv_path,
                dtype={cfg['subset']: str, 'authorId': str, 'articleId': str},
                encoding='utf8',
                low_memory=False
            )

            # 2. 清洗数据
            new_df = dataClean(new_df)
            if new_df.empty:
                os.remove(csv_path)
                continue

            # 3. 内存中去重
            new_df.drop_duplicates(subset=[cfg['subset']], keep='first', inplace=True)

            # ==========================================
            # 4. 核心优化：大模型批量情感分析 (Batch Inference)
            # ==========================================
            if text_col in new_df.columns:
                print(f"[*] 开始对 {table_name} 的 {len(new_df)} 条数据进行大模型情感分析...")
                texts_to_predict = new_df[text_col].astype(str).tolist()

                # 调用批量预测方法，batch_num 可根据 GPU 显存大小调整 (如 64, 128)
                # 假设 check_batch_datas 返回的是 [1, 0, 1...] 或者 ['正面', '负面'...] 格式的列表
                predictions = check_data_batch(texts_to_predict, batch_size=64)

                # 如果 check_batch_datas 返回的是 1/0，可以在这里做个映射；如果是字符串则直接赋值
                # 这里假设我们将其统一映射为中文字符串存入数据库
                sentiment_labels = ['正面' if p == 1 or p == '正面' else '负面' for p in predictions]

                # 将预测结果作为新列加入 DataFrame
                new_df['sentiment_label'] = sentiment_labels
                print(f"[+] {table_name} 情感分析完成！")

            # ==========================================

            # 5. 增量入库逻辑
            temp_table = f"{table_name}_temp"
            dtypedict = {
                'id': VARCHAR(50),
                'articleId': VARCHAR(255)
            }

            with engine.begin() as conn:
                # A. 写入临时表 (此时新表已经包含了 sentiment_label 列)
                new_df.to_sql(temp_table,
                              con=conn,
                              if_exists='replace',
                              index=False,
                              dtype={k: v for k, v in dtypedict.items() if k in new_df.columns})

                # B. 动态构建更新子句 (排除主键，更新其他所有列，包括新加入的 sentiment_label)
                all_columns = [f"`{col}`" for col in new_df.columns]
                update_parts = [f"{col}=VALUES({col})" for col in all_columns if col.strip('`') != cfg['subset']]
                update_clause = ", ".join(update_parts)

                # C. 完整的 SQL 语句
                sync_sql = f"""
                    INSERT INTO {table_name} ({', '.join(all_columns)})
                    SELECT {', '.join(all_columns)} FROM {temp_table}
                    ON DUPLICATE KEY UPDATE {update_clause};
                """

                result = conn.execute(text(sync_sql))
                conn.execute(text(f"DROP TABLE {temp_table};"))

                print(f"[+] 表 {table_name} 增量同步完成：影响行数 {result.rowcount}")

            # 6. 清理本地文件
            os.remove(csv_path)
            print(f"[+] 已清理本地缓存文件: {csv_path}")

        except Exception as e:
            print(f"[!] 处理 {table_name} 时发生异常：{e}")
            traceback.print_exc()


def run_spider_pipeline():
    """
    流水线总入口：供 app.py 定时任务或 API 手动触发调用
    """
    print('\n=== 微博数据采集与分析流水线启动 ===')
    try:
        print('1. 正在爬取微博内容...')
        articleSpiderStart()
        print('--- 微博内容爬取完成 ---')

        print('2. 正在爬取微博评论...')
        commentSpiderStart()
        print('--- 微博评论爬取完成 ---')

        print('3. 开始数据清洗、大模型分析与持久化入库...')
        saveToDbWithLLM()

        print('=== 流水线所有任务处理完毕 ===\n')
    except Exception as e:
        print(f"[!] 流水线执行发生致命异常: {e}")
        traceback.print_exc()


if __name__ == '__main__':
    # 如果直接运行此文件，方便本地测试
    run_spider_pipeline()
