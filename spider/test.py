import requests

url = "https://weibo.com/ajax/feed/hottimeline"
params = {
    "group_id": "102803",
    "containerid": "102803",
    "extparam": "discover|new_feed",
}

headers = {
    "accept": "application/json, text/plain, */*",
    "client-version": "3.0.0",
    "referer": "https://weibo.com/hot/weibo/102803",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36 Edg/147.0.0.0",
    "x-requested-with": "XMLHttpRequest",
    # 必须手动同步这两个值
    "x-xsrf-token": "9aSKbXY0HHrn8PoRYfuIYcJY",
    "cookie": "UOR=www.tongyi.com,open.weibo.com,www.tongyi.com; SUB=_2A25E4bYwDeRhGeFG41AS-CrKzzuIHXVnnrf4rDV8PUJbkNAYLW7dkW1NeK4Wm1d9TtCsRNXqZKInygeW3QnBUZsL; XSRF-TOKEN=9aSKbXY0HHrn8PoRYfuIYcJY; PC_TOKEN=2c983dd8af"
}

response = requests.get(url, params=params, headers=headers)

print(response.status_code)
print(response.json())
