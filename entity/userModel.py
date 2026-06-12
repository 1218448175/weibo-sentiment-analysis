"""
    用户实体类
"""


class User:
    # 编号 主键id
    id = None
    # 用户名
    username = None
    # 密码
    password = None
    # 注册日期
    create_time = None

    def __init__(self, username, password):
        self.username = username
        self.password = password
