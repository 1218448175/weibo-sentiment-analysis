"""
    微博评论内容爬取， 把微博评论信息存入csv文件
    https://weibo.com/ajax/statuses/buildComments?id=5187486403527530&is_show_bulletin=2
"""
import csv
import os
import random
import time
from datetime import datetime

from spider.spider_config import getJsonHtml
from util.stringUtil import clean_string

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get_path(filename):
    """统一获取根目录下文件的绝对路径"""
    return os.path.join(BASE_DIR, 'spider', filename)


def init_csv():
    """
    检查是否存在csv文件，没有则创建
    :return:
    """
    csv_path = get_path('comments_data.csv')
    if not os.path.exists(csv_path):
        with open(csv_path, 'w', newline='', encoding='utf8') as f:
            writer = csv.writer(f)
            writer.writerow([
                "id",  # 评论信息id
                "text",  # 评论内容
                "created_at",  # 创建日期
                "source",  # 发布位置，有些没有
                "like_counts",  # 点赞数
                "articleId",  # 微博id
                "userId",  # 用户id
                "userName",  # 用户名
                "gender",  # 性别
                "userHomeUrl",  # 用户主页地址
            ])


def getAllArticleList():
    """
    获取所有微博信息
    :return:
    """
    articleList = []
    article_csv_path = get_path('articles_data.csv')
    with open(article_csv_path, 'r', encoding='utf8', newline='') as f:
        reader = csv.reader(f)
        next(reader, None)
        for article in reader:
            articleList.append(article)
    return articleList


def parseJson(json_data, article_id):
    """
    解析评论 JSON，返回结构化的列表数据
    """
    # 健壮性检查：确保 json_data 存在且包含 'data' 键
    if not json_data or 'data' not in json_data:
        print(f"警告：微博 {article_id} 未获取到评论数据或被反爬截断")
        return []

    comment_rows = []
    comment_list = json_data.get('data', [])

    for comment in comment_list:
        try:
            # 安全获取用户信息，防止某些注销用户导致 keyerror
            user = comment.get('user', {})
            user_id = user.get('id', '')

            # 性别处理扩展性
            raw_gender = user.get('gender', 'n')
            gender = '女' if raw_gender == 'f' else ('男' if raw_gender == 'm' else '未知')

            # 解析时间
            created_at_raw = comment.get('created_at', '')
            try:
                created_at = datetime.strptime(created_at_raw, '%a %b %d %H:%M:%S %z %Y').strftime('%Y-%m-%d %H:%M:%S')
            except Exception:
                created_at = "时间格式错误"

            # 构造一行数据
            row = [
                str(comment.get('id')),
                clean_string(comment.get('text', '')),  # 使用优化后的工具类
                created_at,
                comment.get('source', '未知').replace('来自', '').strip(),
                comment.get('like_counts', 0),
                str(article_id),
                str(user_id),
                user.get('screen_name', '未知用户'),
                gender,
                f"https://weibo.com/u/{user_id}" if user_id else ""
            ]
            comment_rows.append(row)
        except Exception as e:
            print(f"解析单条评论出错: {e}")
            continue  # 跳过错误条目，继续解析下一条

    return comment_rows


def writeToCsv(rows):
    """
    接收多行数据，一次性追加写入磁盘
    """
    if not rows:
        return
    # 使用 'a' 追加模式，并利用 writerows 批量操作
    csv_path = get_path('comments_data.csv')
    with open(csv_path, 'a', newline='', encoding='utf8') as f:
        writer = csv.writer(f)
        writer.writerows(rows)


def start():
    url = "https://weibo.com/ajax/statuses/buildComments"
    init_csv()

    # 1. 预读取所有博文 ID
    article_list = getAllArticleList()
    print(f'开始爬取评论，共计 {len(article_list)} 条微博待处理')

    for index, article in enumerate(article_list):
        article_id = article[0]
        article_title = article[1][:20]  # 打印时截取前20字，保持日志整洁

        print(f'[{index + 1}/{len(article_list)}] 正在获取博文：【{article_title}...】的评论')

        # 2. 随机延时规避简单反爬
        time.sleep(random.uniform(2, 5))

        params = {
            'id': article_id,
            'is_show_bulletin': 2
        }

        # 3. 获取并解析
        json_html = getJsonHtml(url, params)
        if json_html:
            parsed_data = parseJson(json_html, article_id)

            # 4. 批量保存到文件
            if parsed_data:
                writeToCsv(parsed_data)
                print(f"成功保存 {len(parsed_data)} 条评论")
            else:
                print("该博文暂无有效评论内容")
        else:
            print(f"请求失败，博文 ID: {article_id}")

    print('--- 微博评论数据爬取完毕 ---')


if __name__ == '__main__':
    start()
