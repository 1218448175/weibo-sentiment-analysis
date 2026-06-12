from collections import Counter

import pandas as pd
from flask import Blueprint, render_template, jsonify, request
from snownlp import SnowNLP

import util.mapUtil
from dao import articleDao, commentDao
from util import wordcloudUtil
from llm.weibo_train import check_data_batch

pb = Blueprint('page', __name__, url_prefix='/page', template_folder='templates')


@pb.route('/home')
def home():
    """
    进入主页面，获取相应数据，带到页面去
    :return:
    """
    articleData = articleDao.get7DayArticle()
    xAxis7ArticleData = []
    yAxis7ArticleData = []
    for article in articleData:
        xAxis7ArticleData.append(article[0])
        yAxis7ArticleData.append(article[1])

    # 获取帖子类别数量
    articleTypeAmountList = articleDao.getArticleTypeAcount()
    articleTypeData = []
    for articleType in articleTypeAmountList:
        articleTypeData.append({'value': articleType[1], 'name': articleType[0]})

    # 获取top50评论用户名
    top50CommentUserList = commentDao.getTop50CommentUser()
    # 词云图参数为用空格隔开的字符串
    top50CommentUserNameList = [u[0] for u in top50CommentUserList]
    str = ' '.join(top50CommentUserNameList)
    # 生成词云图
    wordcloudUtil.getWordCloudPic(str, 'comment_mask.jpg', 'comment_user_cloud.jpg')

    # 获取评论数量（最近7天）
    commentAmountList = commentDao.get7CommentAmount()
    commentData = []
    for comment in commentAmountList:
        commentData.append({'value': comment[1], 'name': comment[0]})

    return render_template('index.html', xAxis7ArticleData=xAxis7ArticleData, yAxis7ArticleData=yAxis7ArticleData,
                           articleTypeData=articleTypeData, commentData=commentData)


@pb.route('/homePageData')
def getHomePageData():
    """
    获取主页数据，ajax异步交互 前端每隔5分钟请求一次
    :return:
    """
    totalArticle = articleDao.getTotalArticle()
    topAuthor = articleDao.getTopAuthor()
    topRegion = articleDao.getTopRegion()
    topArticles = articleDao.getArticleTopZan()

    return jsonify(totalArticle=totalArticle, topAuthor=topAuthor, topRegion=topRegion, topArticles=topArticles)


@pb.route('/hotWord')
def hotWord():
    hotwordList = []
    df = pd.read_csv('./fenci/comment_fre.csv', nrows=100)
    for value in df.values:
        hotwordList.append(value[0])

    defaultHotWord = request.args.get('word', default=hotwordList[0])

    # 查找热词出现次数
    hotwordNum = 0
    for value in df.values:
        if defaultHotWord == value[0]:
            hotwordNum = value[1]

    # 获取图表数据
    commentHotWordData = commentDao.getCommentHotWordAmount(defaultHotWord)
    xAxisHotWordData = [comment[0] for comment in commentHotWordData]
    yAxisHotWordData = [comment[1] for comment in commentHotWordData]

    # 获取包含该热词的评论列表
    commentList = commentDao.getCommentByHotWord(defaultHotWord)

    # --- 优化：从该热词对应的评论中统计情感 ---
    # 假设 comment[10] 是 sentiment_label
    relevant_sentiments = [c[10] for c in commentList if c[10]]
    if relevant_sentiments:
        # 取该词下出现次数最多的情感作为展示标签
        sentiments = Counter(relevant_sentiments).most_common(1)[0][0]
    else:
        sentiments = "无"

    return render_template('hotWord.html',
                           hotwordList=hotwordList,
                           defaultHotWord=defaultHotWord,
                           hotwordNum=hotwordNum,
                           sentiments=sentiments,  # 这里传给前端
                           xAxisHotWordData=xAxisHotWordData,
                           yAxisHotWordData=yAxisHotWordData,
                           commentList=commentList)


@pb.route('/articleData')
def articleData():
    """
    微博舆情分析 - 批量优化版
    """
    articleList = articleDao.getAllArticle()

    return render_template('articleData.html', articleList=articleList)


@pb.route('/articleDataAnalysis')
def articleDataAnalysis():
    """
    微博文章数据分析
    :return:
    """
    arcTypeList = []
    df = pd.read_csv('./spider/arcType_data.csv')
    for value in df.values:
        arcTypeList.append(value[0])

    # 获取请求参数, 如果没收到，则设置默认值为第一个列表数据
    defaultArcType = request.args.get('arcType', default=arcTypeList[0])

    # 根据类别获取文章数据
    articleList = articleDao.getArticleByArcType(defaultArcType)
    xDzData = []  # 点赞x轴数据
    xPlData = []  # 评论x轴数据
    xZfData = []  # 转发x轴数据
    rangeNum = 1000
    rangeNum2 = 100

    for item in range(0, 10):
        xDzData.append(str(rangeNum * item) + '-' + str(rangeNum * (item + 1)))
        xPlData.append(str(rangeNum * item) + '-' + str(rangeNum * (item + 1)))
    for item in range(0, 20):
        xZfData.append(str(rangeNum2 * item) + '-' + str(rangeNum2 * (item + 1)))
    xDzData.append('1万+')
    xPlData.append('1万+')
    xZfData.append('2000+')
    yDzData = [0 for x in range(len(xDzData))]  # 点赞y轴数据
    yPlData = [0 for x in range(len(xPlData))]  # 评论y轴数据
    yZfData = [0 for x in range(len(xZfData))]  # 转发y轴数据
    for article in articleList:
        for item in range(len(xDzData)):
            if int(article[4]) < rangeNum * (item + 1):
                yDzData[item] += 1
                break
            elif int(article[4]) > 10000:
                yDzData[len(xDzData) - 1] += 1
                break
            if int(article[3]) < rangeNum * (item + 1):
                yPlData[item] += 1
                break
            elif int(article[3]) > 10000:
                yPlData[len(xPlData) - 1] += 1
                break
        for item in range(len(xZfData)):
            if int(article[2]) < rangeNum2 * (item + 1):
                yZfData[item] += 1
                break
            elif int(article[2]) > 2000:
                yZfData[len(xZfData) - 1] += 1
                break

    return render_template('articleDataAnalysis.html',
                           arcTypeList=arcTypeList,
                           defaultArcType=defaultArcType,
                           xDzData=xDzData,
                           yDzData=yDzData,
                           xPlData=xPlData,
                           yPlData=yPlData,
                           xZfData=xZfData,
                           yZfData=yZfData)


@pb.route('/commentDataAnalysis')
def commentDataAnalysis():
    """
    微博评论数据分析
    :return:
    """
    commentList = commentDao.getAllComment()

    xDzData = []  # 点赞x轴数据
    rangeNum = 5

    for item in range(0, 20):
        xDzData.append(str(rangeNum * item) + '-' + str(rangeNum * (item + 1)))
    xDzData.append('100+')
    yDzData = [0 for x in range(len(xDzData))]
    genderDic = {'男': 0, '女': 0}
    for comment in commentList:
        for item in range(len(xDzData)):
            if int(comment[4]) < rangeNum * (item + 1):
                yDzData[item] += 1
                break
            elif int(comment[4]) > 100:
                yDzData[len(xDzData) - 1] += 1
                break
        if genderDic.get(comment[8], -1) != -1:
            genderDic[comment[8]] += 1
    genderData = [{'name': x[0], 'value': x[1]} for x in genderDic.items()]

    # 用户评论词云图数据，只读取前50条
    df = pd.read_csv('./fenci/comment_fre.csv', nrows=50)
    hotCommentWordList = [x[0] for x in df.values]
    str2 = ' '.join(hotCommentWordList)
    wordcloudUtil.getWordCloudPic(str2, 'comment_mask.jpg', 'comment_cloud.jpg')
    return render_template('commentDataAnalysis.html',
                           xDzData=xDzData,
                           yDzData=yDzData,
                           genderData=genderData)


@pb.route('/articleCloud')
def articleCloud():
    """
    微博内容词云图
    :return:
    """

    # 文章词云图数据，只读取前50条
    df = pd.read_csv('./fenci/article_fre.csv', nrows=50)
    hotArticleWordList = [x[0] for x in df.values]
    str2 = ' '.join(hotArticleWordList)
    wordcloudUtil.getWordCloudPic(str2, 'article_mask.jpg', 'article_cloud.jpg')

    return render_template('articleCloud.html')


@pb.route('/commentCloud')
def commentCloud():
    """
    微博评论词云图
    :return:
    """

    # 用户评论词云图数据，只读取前50条
    df = pd.read_csv('./fenci/comment_fre.csv', nrows=50)
    hotCommentWordList = [x[0] for x in df.values]
    str2 = ' '.join(hotCommentWordList)
    wordcloudUtil.getWordCloudPic(str2, 'comment_mask.jpg', 'comment_cloud.jpg')
    return render_template('commentCloud.html')


@pb.route('/commentUserCloud')
def commentUserCloud():
    """
    微博评论用户词云图
    :return:
    """

    # 获取top50评论用户名
    top50CommentUserList = commentDao.getTop50CommentUser()
    # 词云图参数为用空格隔开的字符串
    top50CommentUserNameList = [u[0] for u in top50CommentUserList]
    str = ' '.join(top50CommentUserNameList)
    # 生成词云图
    wordcloudUtil.getWordCloudPic(str, 'comment_mask.jpg', 'comment_user_cloud.jpg')

    return render_template('commentUserCloud.html')


@pb.route('/ipDataAnalysis')
def ipDataAnalysis():
    city_list = util.mapUtil.cityList

    # 预处理：建立一个“包含关系”的快速查找函数
    def get_province_name(ip_str):
        if not ip_str: return None
        for c in city_list:
            if ip_str in c['province']:
                return c['province']
        return None

    # 统计文章IP
    article_list = articleDao.getAllArticle()
    # 提取所有有效的省份名，然后用 Counter 一次性计数
    article_provinces = [get_province_name(a[5]) for a in article_list if a[5]]
    article_counts = Counter(filter(None, article_provinces))
    articleCityDicList = [{'name': k, 'value': v} for k, v in article_counts.items()]

    # 统计评论IP
    comment_list = commentDao.getAllComment()
    comment_provinces = [get_province_name(c[3]) for c in comment_list if c[3]]
    comment_counts = Counter(filter(None, comment_provinces))
    commentCityDicList = [{'name': k, 'value': v} for k, v in comment_counts.items()]

    return render_template('ipDataAnalysis.html',
                           articleCityDicList=articleCityDicList,
                           commentCityDicList=commentCityDicList)


@pb.route('sentimentAnalysis')
def sentimentAnalysis():
    # --- 1. 处理 CSV 数据 (如果 CSV 没存标签，建议也从数据库统计热词情感) ---
    # 这里维持原样或根据你的热词表结构调整。如果热词没有预存情感，
    # 建议通过 commentDao 获取含有该热词的评论分布
    df = pd.read_csv('./fenci/comment_fre.csv', nrows=100)

    # --- 2. 处理数据库评论数据 ---
    commentList = commentDao.getAllComment()
    # 假设 sentiment_label 在 comment 列表的最后一位 (索引 10)
    comment_labels = [c[10] for c in commentList if c[10]]
    comment_counts = Counter(comment_labels)

    # --- 3. 处理文章数据 ---
    articleList = articleDao.getAllArticle()
    article_labels = [a[12] for a in articleList if a[12]]
    article_counts = Counter(article_labels)

    # --- 4. 组装返回数据 ---
    # 使用 .get('正面', 0) 防止某类情感缺失导致报错
    commentPieData = [
        {'name': '正面', 'value': comment_counts.get('正面', 0)},
        {'name': '负面', 'value': comment_counts.get('负面', 0)}
    ]
    articlePieData = [
        {'name': '正面', 'value': article_counts.get('正面', 0)},
        {'name': '负面', 'value': article_counts.get('负面', 0)}
    ]

    # 热词统计 (示例：这里依然展示前15个词频)
    df2 = pd.read_csv('./fenci/comment_fre.csv', nrows=15)
    xhotData15 = [x[0] for x in df2.values][::-1]
    yhotData15 = [x[1] for x in df2.values][::-1]

    # hotBarData 逻辑也可以从数据库整体统计中获取
    xHotBarData = ['正面', '负面']
    yHotBarData = [comment_counts.get('正面', 0), comment_counts.get('负面', 0)]
    hotTreeMapData = commentPieData

    return render_template('sentimentAnalysis.html',
                           xHotBarData=xHotBarData,
                           yHotBarData=yHotBarData,
                           hotTreeMapData=hotTreeMapData,
                           commentPieData=commentPieData,
                           articlePieData=articlePieData,
                           xHotData15=xhotData15,
                           yHotData15=yhotData15)
