"""
    数据持久化到数据库 主函数
"""

import os
import sys
import traceback

# 将项目根目录加入 sys.path，确保直接运行此脚本时也能找到 config 模块
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from sqlalchemy import create_engine, text

import config

from article_spider import start as articleSpiderStart
from comment_spider import start as commentSpiderStart

# 数据库连接配置 (统一从 config 读取)
engine = create_engine(config.DB_URL)


def dataClean(df):
    """
    数据清洗逻辑：去除空行、重复行及格式化
    :param df: Pandas DataFrame
    :return: 清洗后的 DataFrame
    """
    if df is None or df.empty:
        return df

    # 1. 去除所有字段全为空的行
    df.dropna(how='all', inplace=True)

    # 2. 确保时间字段格式统一（如果存在的话）
    if 'created_at' in df.columns:
        df['created_at'] = pd.to_datetime(df['created_at'], errors='coerce')

    # 3. 这里的扩展：可以根据需要去除特定的干扰字符或测试数据
    return df


def saveToDb():
    """
    持久化到数据库：
    逻辑：读取CSV -> 写入临时表 -> SQL增量同步到正式表 -> 删除临时表
    好处：不会因全表读取导致内存溢出，不会破坏正式表的索引和主键。
    """
    configs = [
        # subset 对应数据库的主键/唯一键
        {'csv': 'article_data.csv', 'table': 't_article', 'subset': 'id'},
        {'csv': 'comment_data.csv', 'table': 't_comment', 'subset': 'id'}
    ]

    for cfg in configs:
        csv_path = cfg['csv']
        table_name = cfg['table']

        if not os.path.exists(csv_path):
            print(f"[-] 找不到文件 {csv_path}，跳过该表。")
            continue

        try:
            # 1. 读取 CSV
            # 关键：dtype 强制指定 ID 为字符串，防止科学计数法丢失精度
            # 关键：low_memory=False 处理大文件，encoding='utf8' 匹配爬虫输出
            new_df = pd.read_csv(
                csv_path,
                dtype={cfg['subset']: str, 'authorId': str, 'articleId': str},
                encoding='utf8',
                low_memory=False
            )

            # 2. 调用清洗函数
            new_df = dataClean(new_df)
            if new_df.empty:
                os.remove(csv_path)
                continue

            # 3. 内存中去重（防止单次爬取文件中存在重复 ID）
            new_df.drop_duplicates(subset=[cfg['subset']], keep='first', inplace=True)

            # 4. 增量入库逻辑 (使用 ON DUPLICATE KEY UPDATE)
            temp_table = f"{table_name}_temp"

            with engine.begin() as conn:
                # A. 写入临时表
                new_df.to_sql(temp_table, con=conn, if_exists='replace', index=False)

                # B. 确保正式表存在
                conn.execute(text(f"CREATE TABLE IF NOT EXISTS {table_name} LIKE {temp_table};"))

                # C. 动态构建更新子句
                # 我们需要排除主键 ID，更新其他所有列
                all_columns = [f"`{col}`" for col in new_df.columns]
                update_parts = [f"{col}=VALUES({col})" for col in all_columns if col.strip('`') != cfg['subset']]
                update_clause = ", ".join(update_parts)

                # D. 完整的 SQL 语句
                # 逻辑：尝试插入全部，如果 ID 重复，则更新后面指定的字段
                sync_sql = f"""
                                INSERT INTO {table_name} ({', '.join(all_columns)})
                                SELECT {', '.join(all_columns)} FROM {temp_table}
                                ON DUPLICATE KEY UPDATE {update_clause};
                            """

                result = conn.execute(text(sync_sql))
                conn.execute(text(f"DROP TABLE {temp_table};"))

                print(f"[+] 表 {table_name} 增量同步完成：影响行数 {result.rowcount}")

            # 5. 清理本地文件
            os.remove(csv_path)
            print(f"[+] 已清理本地缓存文件: {csv_path}")

        except Exception as e:
            print(f"[!] 处理 {table_name} 时发生异常：{e}")
            traceback.print_exc()


if __name__ == '__main__':
    # 整个流程的编排
    print('=== 微博数据采集系统启动 ===')

    print('1. 正在爬取微博内容...')
    articleSpiderStart()
    print('--- 微博内容爬取完成 ---')

    print('2. 正在爬取微博评论...')
    commentSpiderStart()
    print('--- 微博评论爬取完成 ---')

    print('3. 开始数据清洗与持久化入库...')
    saveToDb()

    print('=== 所有任务处理完毕 ===')
