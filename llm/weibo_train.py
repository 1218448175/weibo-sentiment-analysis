import os
import torch
from transformers import BertTokenizer, BertModel
import config
from tqdm import tqdm

# --- 环境初始化 ---
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model_path = os.path.join(config.model_path, 'Bert-base-chinese')

# 1. 加载分词器和基础模型
tokenizer = BertTokenizer.from_pretrained(model_path)
pretrained_model = BertModel.from_pretrained(model_path).to(device)


# 2. 定义下游任务模型结构
class DownStreamModel(torch.nn.Module):
    def __init__(self):
        super(DownStreamModel, self).__init__()
        self.fc = torch.nn.Linear(768, 2)

    def forward(self, input_ids, attention_mask, token_type_ids):
        # 推理模式下，不计算 BERT 的梯度
        with torch.no_grad():
            output = pretrained_model(
                input_ids=input_ids,
                attention_mask=attention_mask,
                token_type_ids=token_type_ids
            )
        # 取 [CLS] 向量进行分类
        out = self.fc(output.last_hidden_state[:, 0, :])
        return out


# 3. 初始化并加载训练好的权重
model = DownStreamModel().to(device)
best_model_file = os.path.join(config.model_path, 'best_model.pth')
if os.path.exists(best_model_file):
    model.load_state_dict(torch.load(best_model_file, map_location=device))
model.eval()


def check_data_batch(data_list, batch_size=16):
    """
    分批次推理逻辑
    :param data_list: 文本数组
    :param batch_size: 批次大小，CPU 建议 8-16，GPU 可根据显存调大
    :return: 情感标签数组
    """
    results = []
    total_data = len(data_list)

    print(f'开始批量预测，总计: {total_data} 条数据')

    # 使用 tqdm 进度条，步长为 batch_size
    for i in tqdm(range(0, total_data, batch_size), desc="模型推理中"):
        # 切片获取当前批次的文本
        batch_texts = data_list[i: i + batch_size]

        # 批量分词编码
        inputs = tokenizer(
            batch_texts,
            add_special_tokens=True,
            max_length=80,  # 长度保持与训练时一致
            padding=True,  # 动态填充，比固定填充更省显存
            truncation=True,
            return_tensors='pt',
            return_token_type_ids=True
        ).to(device)

        # 禁用梯度进行推理
        with torch.no_grad():
            out = model(
                input_ids=inputs['input_ids'],
                attention_mask=inputs['attention_mask'],
                token_type_ids=inputs['token_type_ids']
            )

            # 获取当前批次的预测索引
            predictions = torch.argmax(out, dim=1)

            # 解析结果
            for pred in predictions:
                sentiment = pred.item()
                results.append('正面' if sentiment == 1 else '负面')

    print('预测结束')
    return results


if __name__ == '__main__':
    # 测试数据
    test_data = ['我非常难过', '今天天气不错', '这部电影真的太好看了'] * 10

    # 执行批量推理
    final_results = check_data_batch(test_data, batch_size=8)

    # 打印前三个结果
    for text, label in list(zip(test_data, final_results))[:3]:
        print(f"[{label}] -> {text}")
