"""
    微博类别爬取， 村csv文件
    类别接口：https://weibo.com/ajax/feed/allGroups
"""
import csv
import os

import requests
from spider_config import getJsonHtml


def init_csv():
    """
    初始化操作，判断csv文件是否存在，不存在就创建
    :return:
    """
    if not os.path.exists('arcType_data.csv'):  # 不存在则创建一个
        with open('arcType_data.csv', 'w', newline='',
                  encoding='utf8') as f:  # newline=''参数，表示禁用换行符，用于避免处理csv文件时出现不必要的空行
            writer = csv.writer(f)
            writer.writerow([
                '类别标题(title)',
                '分组id(gid)',
                '分类id(containerid)',
            ])


def parseJson(json_data):
    """
    解析json数据并返回结果列表
    """
    results = []
    try:
        # 修改点 4: 移除 numpy.append，使用原生列表加法
        # 注意：这里依然沿用索引[3]和[4]，实际建议先检查长度或键名
        groups = json_data['groups'][3]['group'] + json_data['groups'][4]['group']

        for arc_type in groups:
            row = [
                arc_type.get('title', ''),
                arc_type.get('gid', ''),
                arc_type.get('containerid', '')
            ]
            results.append(row)
    except (KeyError, IndexError) as e:
        print(f"解析JSON结构异常: {e}")

    return results


def writeToCsv(rows):
    """
    批量写入csv文件
    接收列表，一次性追加写入，减少磁盘IO
    """
    if not rows:
        return
    with open('arcType_data.csv', 'a', newline='', encoding='utf8') as f:
        writer = csv.writer(f)
        writer.writerows(rows)  # 使用 writerows 批量写入


def start():
    init_csv()
    url = 'https://weibo.com/ajax/feed/allGroups'
    jsonHtml = getJsonHtml(url)

    if jsonHtml:
        data_list = parseJson(jsonHtml)  # 获取解析后的列表
        if data_list:
            writeToCsv(data_list)  # 批量写入
            print(f"成功抓取并写入 {len(data_list)} 条分类数据。")
    else:
        print("未获取到有效数据，请检查 headers 中的 Cookie。")


if __name__ == '__main__':
    start()
