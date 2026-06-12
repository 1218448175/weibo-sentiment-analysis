import requests
import json
import time
import os
from playwright.sync_api import sync_playwright

# 1. 初始 headers 结构
headers = {
    "accept": "application/json, text/plain, */*",
    "client-version": "3.0.0",
    "referer": "https://weibo.com/hot/weibo/102803",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "x-requested-with": "XMLHttpRequest",
    "x-xsrf-token": "",  # 待自动同步
    "cookie": ""  # 待自动同步
}

session = requests.Session()


def refresh_headers_with_playwright():
    """
    启动浏览器进行登录，并自动更新全局变量 headers
    """
    global headers
    print("[*] 正在启动 Playwright 浏览器进行登录...")

    with sync_playwright() as p:
        # 建议设为 headless=False，以便你手动扫码或确认登录状态
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        # 访问微博登录页
        page.goto("https://weibo.com/login.php")

        print("[!] 请在弹出的浏览器中完成登录（扫码或账号密码）...")
        # 循环检测：直到发现 XSRF-TOKEN 和 SUB 出现，说明登录成功
        # 或者设置一个固定等待时间让用户操作
        timeout = 120  # 最大等待 120 秒
        start_time = time.time()

        while time.time() - start_time < timeout:
            cookies = context.cookies()
            cookie_map = {c['name']: c['value'] for c in cookies}

            if 'SUB' in cookie_map and 'XSRF-TOKEN' in cookie_map:
                print("[+] 检测到登录成功，正在提取凭证...")

                # 构造 Cookie 字符串
                cookie_str = "; ".join([f"{c['name']}={c['value']}" for c in cookies])

                # 更新全局 headers
                headers["cookie"] = cookie_str
                headers["x-xsrf-token"] = cookie_map['XSRF-TOKEN']

                print("[+] Headers 已更新成功！")
                break
            time.sleep(2)
        else:
            print("[-] 登录超时或未能获取到关键 Cookie")

        browser.close()


def getJsonHtml(url, params=None):
    try:
        # 此时的 headers 已经是最新保存的了
        response = session.get(url, headers=headers, params=params, timeout=15)

        if response.status_code == 403:
            print("[-] 触发 403：访问被拒绝。正在尝试重新登录更新 Headers...")
            refresh_headers_with_playwright()
            # 递归重试一次
            return getJsonHtml(url, params)

        if response.status_code == 200:
            return response.json()
        else:
            print(f"[-] 状态码：{response.status_code}")
    except Exception as e:
        print(f"请求出错: {e}")
    return None


if __name__ == '__main__':
    # 第一次运行建议先强制登录一次
    refresh_headers_with_playwright()

    url = 'https://weibo.com/ajax/feed/hottimeline'
    params = {
        "group_id": 102803,
        "containerid": 102803,
        "extparam": "discover|new_feed",
    }
    js = getJsonHtml(url, params)
    print(js)
