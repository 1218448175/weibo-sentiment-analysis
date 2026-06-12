import re
import jieba
import pandas as pd

from collections import Counter
from dao import articleDao


def getStopWordSet():
    """获取停用词集合 (使用 set 提高查询速度)"""
    try:
        with open('stopWords.txt', encoding='utf-8') as f:
            return {line.strip() for line in f if line.strip()}
    except FileNotFoundError:
        return set()


def word_fre_count():
    """
    高效词频统计
    """
    stop_words = getStopWordSet()
    counter = Counter()

    # 逐条获取评论，避免一次性内存爆炸
    articles = articleDao.getAllArticle()

    for article in articles:

        if not article[1]:
            continue
        content = article[1].strip()

        # 分词
        seg_list = jieba.cut(content)

        for word in seg_list:
            word = word.strip()
            # 过滤逻辑：
            # 1. 长度大于1
            # 2. 不在停用词表
            # 3. 不是纯数字 (r'^\d+$')
            if len(word) > 1 and word not in stop_words and not re.match(r'^\d+$', word):
                counter[word] += 1

    # 使用 Counter 自带的 most_common 进行排序，效率极高
    return counter.most_common()


def outArticleFreToCsv(sorted_list):
    """保存结果"""
    df = pd.DataFrame(sorted_list, columns=['热词', '数量'])
    df.to_csv('article_fre.csv', index=False, encoding='utf_8_sig')  # utf_8_sig 解决 Excel 打开乱码
    print(f"词频统计完成，已保存至 article_fre.csv，共记录 {len(sorted_list)} 个热词。")


if __name__ == '__main__':
    result = word_fre_count()
    outArticleFreToCsv(result)
