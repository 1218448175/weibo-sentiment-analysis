import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import config
from tqdm import tqdm
import os

# 使用CPu
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

Path = os.path.join(config.model_path, "Bert-base-chinese")

# 加载分词器
tokenizer = AutoTokenizer.from_pretrained(Path)

# 加载模型
model = AutoModelForSequenceClassification.from_pretrained(Path)

# 1. 确保模型处于评估模式且在正确的设备上 (建议移到函数外初始化)
model.eval()
model.to(device)


def data_classfication_batch(data_list, batch_size=16):
    """
    batch_size: 建议设为 8, 16 或 32。CPU 环境不宜过大。
    """
    model.eval()
    model.to(device)

    results = []
    total_data = len(data_list)

    print(f'开始预测，总计: {total_data} 条数据')

    # 使用 tqdm 创建进度条
    # range(0, total_data, batch_size) 按照步长跳跃，实现分批
    for i in tqdm(range(0, total_data, batch_size), desc="模型推理中"):
        # 切片获取当前批次的数据
        batch_texts = data_list[i: i + batch_size]

        # 批量编码
        inputs = tokenizer(batch_texts,
                           return_tensors='pt',
                           truncation=True,
                           max_length=40,  # 建议设为 40-64
                           padding=True
                           ).to(device)

        # 禁用梯度计算
        with torch.no_grad():
            output = model(**inputs)

        # 获取当前批次的预测结果
        logits = output.logits
        predictions = torch.argmax(logits, dim=-1)

        # 将当前批次结果转为标签并存入结果列表
        for pred in predictions:
            sentiment = pred.item()
            results.append('正面' if sentiment == 1 else '负面')

    print('预测结束')
    return results


if __name__ == '__main__':
    result = data_classfication_batch(['开心'])
    print(result)
