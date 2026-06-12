# 使用设备（CPU/GPU）
import torch
from transformers import BertModel
import os
import config

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(device)

# 加载预训练模型
pretrained_model = BertModel.from_pretrained(os.path.join(config.model_path, 'Bert-base-chinese')).to(device)


# 定义下游任务（增量模型）
class DownStreamModel(torch.nn.Module):
    def __init__(self):
        super(DownStreamModel, self).__init__()
        # 下游加一个全连接层实现二分类任务
        self.fc = torch.nn.Linear(768, 2)

    def forward(self, input_ids, attention_mask, token_type_ids):
        with torch.no_grad():  # 冻结BERT模型，不需要计算
            # 获取最后一层隐藏层的输出
            output = pretrained_model(input_ids=input_ids, attention_mask=attention_mask, token_type_ids=token_type_ids)
        # 增量模型参与训练
        out = self.fc(output.last_hidden_state[:, 0, :])
        return out
