"""
    微博信息爬取：https://weibo.com/ajax/feed/hottimeline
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
    csv_path = get_path('articles_data.csv')
    if not os.path.exists(csv_path):
        with open(csv_path, 'w', newline='', encoding='utf8') as f:
            writer = csv.writer(f)
            writer.writerow([
                "id",  # 帖子id
                "text_raw",  # 内容
                "reposts_count",  # 转发数
                "comments_count",  # 评论数
                "attitudes_count",  # 点赞数
                "region_name",  # 发布地址
                "created_at",  # 创建日期
                "articleType",  # 文章类型
                "articleUrl",  # 文章地址
                "authorId",  # 用户id
                "authorName",  # 用户名
                "authorHomeUrl",  # 用户主页地址
            ])


def getAllTypeList():
    """
    获取所有类别，列表存储
    :return:
    """
    allTypeList = []
    # 使用 get_path 包装文件名
    type_csv_path = get_path('arcType_data.csv')
    if not os.path.exists(type_csv_path):
        print(f"[-] 错误：找不到分类文件 {type_csv_path}")
        return []
    with open(type_csv_path, 'r', encoding='utf8',
              newline='') as f:
        reader = csv.reader(f)
        next(reader, None)  # 没有下一行返回none
        for articleType in reader:
            allTypeList.append(articleType)

    return allTypeList


def parseJson(json_data, articleType):
    """
    解析json数据, 返回列表
    :param json:
    :param articleType:
    :return:
    """
    if not json_data or 'statuses' not in json_data:
        return None

    rows_to_write = []
    for article in json_data['statuses']:
        # 使用 .get 保护，防止 KeyError
        user = article.get('user', {})

        row = [
            str(article.get('id')),
            clean_string(article.get('text_raw', '')),
            article.get('reposts_count', 0),
            article.get('comments_count', 0),
            article.get('attitudes_count', 0),
            article.get('region_name', '未知').replace('发布于', '').strip(),
            datetime.strptime(article['created_at'], '%a %b %d %H:%M:%S %z %Y').strftime('%Y-%m-%d %H:%M:%S'),
            articleType,  # 对应表头的 articleType
            f"https://weibo.com/{user.get('id')}/{article.get('mblogid')}",
            str(user.get('id')),
            user.get('screen_name'),
            f"https://weibo.com/u/{user.get('id')}"
        ]
        rows_to_write.append(row)

    return rows_to_write


def writeToCsv(rows):
    """
    批量写入csv文件
    接收列表，一次性追加写入，减少磁盘IO
    """
    if not rows:
        return
    # 使用 get_path 包装文件名
    csv_path = get_path('articles_data.csv')
    with open(csv_path, 'a', newline='', encoding='utf8') as f:
        writer = csv.writer(f)
        writer.writerows(rows)  # 使用 writerows 批量写入


def start():
    url = 'https://weibo.com/ajax/feed/hottimeline'
    init_csv()  # 初始化
    allTypeList = getAllTypeList()  # 获取所有类别列表
    print('开始爬取微博内容')
    for articleType in allTypeList:  # 根据类别爬取内容
        print('正在爬取类型为：【%s】的微博数据' % articleType[0])
        time.sleep(random.uniform(2, 5))  # 降低请求密度，规避反爬
        params = {  # 构造下一个类别的请求参数
            "group_id": articleType[1],
            "containerid": articleType[2],
            "extparam": "discover|new_feed",
        }
        jsonHtml = getJsonHtml(url, params)  # 获取html数据
        articleList = parseJson(jsonHtml, articleType[0])  # 解析json数据,返回列表
        writeToCsv(articleList)  # 写入csv

    print('爬取完成')


if __name__ == '__main__':
    start()
