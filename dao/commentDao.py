"""
    微博评论信息数据访问对象，Data Access Object
"""
from util import dbUtil


def getAllComment():
    """
    获取所有评论信息
    :return:
    """
    con = None
    try:
        con = dbUtil.getConnect()
        cursor = con.cursor()
        sql = "select * from t_comment where text != ''"
        cursor.execute(sql)
        return cursor.fetchall()
    except Exception as e:
        print('异常：', e)
        con.rollback()
        return None
    finally:
        dbUtil.closeConnect(con)


def getTop50CommentUser():
    """
    获取top前50评论量的用户名
    :return:
    """
    con = None
    try:
        con = dbUtil.getConnect()
        cursor = con.cursor()
        sql = "SELECT userName, COUNT(userName) as unCount from t_comment GROUP BY userName ORDER BY unCount DESC LIMIT 0,50"
        cursor.execute(sql)
        return cursor.fetchall()
    except Exception as e:
        print('异常：', e)
        con.rollback()
        return None
    finally:
        dbUtil.closeConnect(con)


def get7CommentAmount():
    """
    获取最近7天每天的评论量
    :return:
    """
    con = None
    try:
        con = dbUtil.getConnect()
        cur = con.cursor()
        sql = "SELECT date_format(created_at, '%Y-%m-%d') AS commentDate , count(created_at) AS commentTotal FROM t_comment GROUP BY commentDate ORDER BY commentDate DESC LIMIT 0,7"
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


def getCommentByHotWord(hotWord):
    """
    根据热词查询评论信息
    :param hotWord:
    :return:
    """
    con = None
    try:
        con = dbUtil.getConnect()
        cur = con.cursor()
        sql = "SELECT * FROM t_comment WHERE LOCATE(%s, text) > 0"
        cur.execute(sql, (hotWord,))
        return cur.fetchall()
    except Exception as e:
        print('发生异常：', e)
        if con is not None:
            con.rollback()
        return None
    finally:
        if con is not None:
            dbUtil.closeConnect(con)


def getCommentHotWordAmount(hotWord):
    """
    获取含有热词的评论量
    :return:
    """
    con = None
    try:
        con = dbUtil.getConnect()
        cur = con.cursor()
        sql = "SELECT DATE_FORMAT(created_at, '%%Y-%%m-%%d') AS commentDate,COUNT(text) AS commentTotal FROM t_comment WHERE LOCATE(%s,text)>0 GROUP BY DATE_FORMAT(created_at, '%%Y-%%m-%%d') ORDER BY commentDate DESC"
        cur.execute(sql, (hotWord,))
        return cur.fetchall()
    except Exception as e:
        print('发生异常：', e)
        if con is not None:
            con.rollback()
        return None
    finally:
        if con is not None:
            dbUtil.closeConnect(con)
