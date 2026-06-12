import datetime

from flask import Blueprint, request, render_template, jsonify, session, redirect

from entity.userModel import User
from util.md5Util import MD5Utility
from dao import userDao

ub = Blueprint('user', __name__, url_prefix='/user', template_folder='templates')


@ub.route('/login', methods=['GET', 'POST'])
def login():
    """
    用户登录
    :return:
    """
    if request.method == 'GET':
        # get请求返回登录页面
        return render_template('login.html')
    else:
        # post请求，先获取用户名与密码
        username = request.form.get('username')
        password = request.form.get('password')
        # 空值验证
        if username is None or username.strip() == '':
            return jsonify(error=True, info='用户名不能为空')
        if password is None or password.strip() == '':
            return jsonify(error=True, info='密码不能为空')

        # 实例化用户对象
        user = User(username, MD5Utility.encrypt(password))
        # 进行登录验证
        resultUser = userDao.login(user)
        if resultUser:
            # 登录成功
            session['user'] = resultUser
            return jsonify(result=True, info='ok')
        else:
            return jsonify(error=True, info='用户名或密码错误')


@ub.route('/register', methods=['GET', 'POST'])
def register():
    """
    用户注册
    :return:
    """
    if request.method == 'GET':
        return render_template('register.html')
    else:
        username = request.form.get('username')
        password = request.form.get('password')
        password2 = request.form.get('password2')
        if username is None or username.strip() == '':
            return jsonify(error=True, info='用户名不能为空')
        if password is None or password.strip() == '':
            return jsonify(error=True, info='密码不能为空')
        if password2 is None or password2.strip() == '':
            return jsonify(error=True, info='确认密码不能为空')
        if password != password2:
            return jsonify(error=True, info='确认密码错误')
        else:
            if userDao.getByUsername(username):
                return jsonify(error=True, info='用户名已存在')
            else:
                user = User(username, MD5Utility.encrypt(password))
                user.create_time = datetime.datetime.now()
                if userDao.add(user) is not None:
                    return jsonify(success=True, info='注册成功')
                else:
                    return jsonify(error=True, info='注册失败，请联系管理员！')


@ub.route('/logout')
def logout():
    """
    安全退出 注销
    :return:
    """
    session.clear()
    return redirect('/user/login')
