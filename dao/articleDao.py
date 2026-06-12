"""
    微博帖子数据访问对象
"""
from util import dbUtil


def getTotalArticle():
    """
    获取帖子总数
    :return:
    """
    con = None
    try:
        con = dbUtil.getConnect()
        cur = con.cursor()
        sql = "SELECT COUNT(*) FROM t_article "
        cur.execute(sql)
        return cur.fetchone()[0]
    except Exception as e:
        print('发生异常：', e)
        if con is not None:
            con.rollback()
        return None
    finally:
        if con is not None:
            dbUtil.closeConnect(con)


def getTopAuthor():
    """
    获取点赞最高的城市
    :return:
    """
    con = None
    try:
        con = dbUtil.getConnect()
        cur = con.cursor()
        sql = sql = "SELECT authorName FROM t_article ORDER BY attitudes_count DESC LIMIT 0,1"
        cur.execute(sql)
        return cur.fetchone()[0]
    except Exception as e:
        print('发生异常：', e)
        if con is not None:
            con.rollback()
        return None
    finally:
        if con is not None:
            dbUtil.closeConnect(con)


def getTopRegion():
    """
    获取点赞最高的帖子所在城市
    :return:
    """
    con = None
    try:
        con = dbUtil.getConnect()
        cur = con.cursor()
        sql = "SELECT region_name FROM t_article GROUP BY region_name ORDER BY SUM(attitudes_count) DESC LIMIT 0,1"
        cur.execute(sql)
        return cur.fetchone()[0]
    except Exception as e:
        print('发生异常：', e)
        if con is not None:
            con.rollback()
        return None
    finally:
        if con is not None:
            dbUtil.closeConnect(con)


def getArticleTopZan():
    """
    获取点赞最高的6条帖子
    :return:
    """
    con = None
    try:
        con = dbUtil.getConnect()
        cur = con.cursor()
        sql = "SELECT text_raw, attitudes_count FROM t_article ORDER BY attitudes_count DESC LIMIT 0,6"
        cur.execute(sql)
        return cur.fetchall()
    except Exception as e:
        print('发生异常：', e)
        if con is not None:
            con.rollback()
        return None
    finally:
        if con is not None:
            dbUtil.closeConnect(con)


def get7DayArticle():
    """
    获取最近7天微博帖子数量
    :return:
    """
    con = None
    try:
        con = dbUtil.getConnect()
        cur = con.cursor()
        sql = "SELECT date_format(created_at, '%Y-%m-%d') AS articleDate , count(text_raw) AS articleTotal FROM t_article GROUP BY articleDate order by articleDate DESC LIMIT 0,7"
        cur.execute(sql)
        return cur.fetchall()
    except Exception as e:
        print('发生异常：', e)
        if con is not None:
            con.rollback()
        return None
    finally:
        if con is not None:
            dbUtil.closeConnect(con)


def getArticleTypeAcount():
    """
    获取帖子类别数量
    :return:
    """
    con = None
    try:
        con = dbUtil.getConnect()
        cur = con.cursor()
        sql = "select articleType, count(articleType) as typeCount from t_article group by articleType order by typeCount limit 0,10"
        cur.execute(sql)
        return cur.fetchall()
    except Exception as e:
        print('发生异常：', e)
        if con is not None:
            con.rollback()
        return None
    finally:
        if con is not None:
            dbUtil.closeConnect(con)


def getAllArticle():
    """
    获取所有帖子数据
    :return:
    """
    con = None
    try:
        con = dbUtil.getConnect()
        cur = con.cursor()
        sql = "select * from t_article WHERE text_raw IS NOT NULL AND text_raw != ''"
        cur.execute(sql)
        return cur.fetchall()
    except Exception as e:
        print('发生异常：', e)
        if con is not None:
            con.rollback()
        return None
    finally:
        if con is not None:
            dbUtil.closeConnect(con)


def getArticleByArcType(arcType):
    """
    根据类别查找帖子
    :param arcType:
    :return:
    """
    con = None
    try:
        con = dbUtil.getConnect()
        cur = con.cursor()
        sql = "select * from t_article where articleType = %s AND text_raw IS NOT NULL AND text_raw != ''"
        cur.execute(sql, (arcType,))
        return cur.fetchall()
    except Exception as e:
        print('发生异常：', e)
        if con is not None:
            con.rollback()
        return None
    finally:
        if con is not None:
            dbUtil.closeConnect(con)
