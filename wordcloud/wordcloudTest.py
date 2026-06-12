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
    img = Image.open(maskImg)  # 形状模板图片
    img_arr = np.array(img)  # 转换成np数组
    wc = WordCloud(
        width=800,
        height=600,
        background_color='white',
        colormap='jet',
        font_path='STHUPO.TTF',
        mask=img_arr,
        random_state=42,
    )
    # 生成图片
    wc.generate_from_text(text)

    # 绘制图片
    plt.imshow(wc)

    # 隐藏坐标轴
    plt.axis('off')

    # 保存图片
    plt.savefig(outImg, dpi=500)
