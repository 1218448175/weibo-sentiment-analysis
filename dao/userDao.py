"""
    用户数据访问对象
"""
from entity.userModel import User
from util import dbUtil


def login(user: User):
    """
    登录判断
    :param user:
    :return:
    """
    con = None
    try:
        # 获取数据库连接
        con = dbUtil.getConnect()
        # 获取游标
        cur = con.cursor()
        # 匹配数据库中数据
        sql = "SELECT * FROM t_user WHERE username=%s and password=%s"
        cur.execute(sql, (user.username, user.password))
        result = cur.fetchone()
        return result
    except Exception as e:
        print('异常:', e)
        # 回滚
        if con:
            con.rollback()
        return None
    finally:
        if con:
            dbUtil.closeConnect(con)


def add(user: User):
    """
    用户添加
    :param user:
    :return:
    """
    con = None
    try:
        con = dbUtil.getConnect()
        cur = con.cursor()
        # 1. 使用参数化查询防止 SQL 注入
        # 2. 注意：如果表字段顺序有变，建议显式列出字段名 INSERT INTO t_user(username, password, create_time) ...
        sql = "INSERT INTO t_user (username, password, create_time) VALUES (%s, %s, %s)"
        cur.execute(sql, (user.username, user.password, user.create_time))
        # 提交
        con.commit()
        return cur.rowcount
    except Exception as e:
        print('添加失败', e)
        if con:
            con.rollback()
        return None
    finally:
        if con:
            dbUtil.closeConnect(con)


def getByUsername(userName: str):
    """
    根据用户名查询信息
    :param userName:
    :return:
    """
    con = None
    try:
        con = dbUtil.getConnect()
        cur = con.cursor()
        # 参数化查询：即使只有一个参数也要用元组传递
        sql = "SELECT * FROM t_user WHERE username = %s"
        cur.execute(sql, (userName,))
        # 返回查询结果条数
        result = cur.fetchall()
        return result
    except Exception as e:
        print('异常：', e)
        if con:
            con.rollback()
        return None
    finally:
        if con:
            dbUtil.closeConnect(con)
