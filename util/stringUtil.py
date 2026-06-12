import re


def remove_all_tags(html_text):
    """
    去除 HTML 标签（如 <a>, <br>, <span> 等）
    """
    if not html_text:
        return ""
    # 匹配 <...> 结构的标签并替换为空
    return re.sub(r'<[^>]+>', '', html_text)


def remove_urls(text):
    """
    精准移除 URL 链接
    """
    # 匹配 http/https 链接直到遇到空格或特殊终止符
    url_pattern = r'https?://(?:[-\w.]|(?:%[\da-fA-F]{2}))+[/\w\.\-?=%&:#@$,;+!]*'
    return re.sub(url_pattern, '', text)


def clean_string(text):
    """
    综合清洗逻辑：增加可读性、安全性和扩展性
    """
    if not text or not isinstance(text, str):
        return ""

    # 1. 预处理：去除 HTML 和 URL
    text = remove_all_tags(text)
    text = remove_urls(text)

    # 2. 核心清洗逻辑 (方案：保留汉字、字母、数字、常用中文标点和空格)
    # \u4e00-\u9fff: 基本汉字
    # \u3400-\u4dbf: 扩展 A 区汉字
    # a-zA-Z0-9: 基础数字字母
    # ，。！？；：“”（）: 常用中文标点
    # \s: 保留空格/换行，防止词语粘连
    pattern = re.compile(r'[\u4e00-\u9fff\u3400-\u4dbfa-zA-Z0-9，。！？；：“”（）\s]')

    # 提取符合条件的字符并拼接
    cleaned_chars = pattern.findall(text)
    text = ''.join(cleaned_chars)

    # 3. 后处理：规范化空格
    # 将多个连续空格或换行压缩为一个空格，并去除首尾空白
    text = re.sub(r'\s+', ' ', text).strip()

    return text
