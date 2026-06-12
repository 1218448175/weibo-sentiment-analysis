import hashlib


class MD5Utility:
    @staticmethod
    def encrypt(text: str, encoding: str = 'utf-8') -> str:
        """
        对输入的文本进行md5加密
        :param text: 待加密的文本
        :param encoding: 编码格式，默认utf8
        :return: 32位16进制字符串
        """
        try:
            # 创建md5对象
            md5 = hashlib.md5()
            # 更新md5内容
            md5.update(text.encode(encoding))
            # 返回16进制字符串
            return md5.hexdigest()
        except Exception as e:
            print('md5加密出错:', e)
            return 'md5加密错误'

    @staticmethod
    def verify(text: str, md5_hash: str, encoding: str = 'utf-8') -> bool:
        """
        验证文本的md5值与给定md5值是否一致
        :param text: 待验证文本
        :param md5_hash: 目标文本的md5值
        :param encoding: 编码方式
        :return: 返回验证结果，bool类
        """
        # 计算文本md5值
        encrypted = MD5Utility.encrypt(text, encoding)
        return encrypted == md5_hash
