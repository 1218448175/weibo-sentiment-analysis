import os

import numpy as np
from PIL import Image
from matplotlib import pyplot as plt

from wordcloud import WordCloud


def getWordCloudPic(text, maskImg, outImg):
    """
    生成词云图
    :param text: 词云 空格隔开
    :param maskImg: 形状图片路径
    :param outImg: 输出图片文件名
    :return:
    """
    # 1. 安全的路径处理
    static_path = os.path.join(os.getcwd(), 'static')
    mask_path = os.path.join(static_path, maskImg.lstrip('/'))
    save_path = os.path.join(static_path, outImg.lstrip('/'))

    try:
        img = Image.open(mask_path)
        img_arr = np.array(img)
        # 字体目录
        ttf_path = os.path.join(static_path, 'STHUPO.TTF')

        # 2. 配置词云
        wc = WordCloud(
            width=800,
            height=600,
            background_color='white',
            colormap='Blues',
            font_path=ttf_path,  # 确保该文件在根目录
            mask=img_arr,
            random_state=42,
            # 增加这一项可以避免单词重复得太离谱
            repeat=False
        )

        wc.generate_from_text(text)

        # 3. 绘图与保存 (增加显式创建和关闭 Figure)
        plt.figure(figsize=(10, 8))
        plt.imshow(wc, interpolation='bilinear')  # interpolation 让图片更平滑
        plt.axis('off')

        # dpi=500 可能会导致图片文件非常大，建议 300 足够了
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"词云图已成功保存至: {save_path}")

    except Exception as e:
        print(f"生成词云发生异常：{e}")
    finally:
        # 4. 关键：释放内存，防止 Flask 进程崩溃
        plt.close('all')
