"""
    数据库连接工具
"""

import config
from pymysql import Connection


def getConnect():
    """
    获取数据连接
    :return: 数据库连接
    """
    con = Connection(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=config.DB_USER,
        passwd=config.DB_PASSWORD,
        database=config.DB_DATABASE,
        autocommit=True,
    )

    return con


def closeConnect(con):
    """
    关闭数据库连接
    :param con:
    :return:
    """
    if con:
        con.close()
    