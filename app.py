import re
import time

from flask import Flask, request, session, redirect, render_template, jsonify
from flask_apscheduler import APScheduler

import config
from spider.spider_module import run_spider_pipeline

from view.user import user
from view.page import page

app = Flask(__name__)
app.secret_key = config.SECRET_KEY
app.register_blueprint(user.ub)
app.register_blueprint(page.pb)


@app.before_request
def before_request():
    """
    鉴权
    :return:
    """
    pat = re.compile(r'^/static')
    if re.search(pat, request.path):
        return
    if request.path == '/user/login':
        return
    if request.path == '/user/register':
        return
    user = session.get('user')
    if user:
        return None
    return redirect('/user/login')


@app.route('/<path:path>')
def catch_all(path):
    """
    404页面
    :param path:
    :return:
    """
    # 内部转发
    return render_template('/404.html')


# 配置 APScheduler
class Config:
    SCHEDULER_API_ENABLED = True
    SCHEDULER_TIMEZONE = 'Asia/Shanghai'


app.config.from_object(Config())
scheduler = APScheduler()
scheduler.init_app(app)
scheduler.start()


# 1. 定时任务：每天晚上 12:00 (00:00) 自动执行
@scheduler.task('cron', id='nightly_spider', hour=0, minute=0)
def scheduled_spider_task():
    print("开始执行每日定时爬虫任务...")
    run_spider_pipeline()


# 2. 手动触发接口：供前端按钮调用
@app.route('/api/trigger_spider', methods=['POST'])
def trigger_spider():
    # 可以在这里加入异步处理或消息队列(如 Celery/Redis)，避免前端长时间等待
    # 简单起见，这里直接调用或使用后台线程
    scheduler.app.apscheduler.add_job(
        func=run_spider_pipeline,
        trigger='date',  # 立即执行一次
        id=f'manual_spider_{int(time.time())}'
    )
    return jsonify({"success": True, "info": "爬虫任务已启动，正在后台抓取并进行情感分析！"})


if __name__ == '__main__':
    app.run()
