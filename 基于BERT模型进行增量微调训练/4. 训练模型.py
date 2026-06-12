from datasets import load_dataset
from torch.utils.data import Dataset, DataLoader
from transformers import BertTokenizer, BertModel
import config
import os
import torch

# --- 优化1：分词器全局实例化，避免在循环中重复加载 ---
tokenizer = BertTokenizer.from_pretrained(os.path.join(config.model_path, 'Bert-base-chinese'))


class MyDataset(Dataset):
    def __init__(self, split):
        # --- 优化2：按需加载，不浪费内存 ---
        file_name = 'weibo_senti_8k_train.csv' if split == 'train' else 'weibo_senti_2k_test.csv'
        dataset = load_dataset(path='csv', data_files=file_name)
        self.data = dataset['train']

    # 获取数据集大小
    def __len__(self):
        return len(self.data)

    # 获取数据集的某个元素
    def __getitem__(self, index):
        sentence = self.data[index]['sentence']
        label = self.data[index]['label']
        return sentence, label


def collate_fn(data):
    sentences = [i[0] for i in data]
    labels = [i[1] for i in data]

    # 批量编码句子
    out = tokenizer(
        text=sentences,  # 输入的文本
        add_special_tokens=True,  # 添加特殊标记
        max_length=80,  # 最大长度
        padding='max_length',  # 填充
        return_attention_mask=True,  # 返回attention_mask，标记有效token位置的掩码
        return_tensors='pt',  # 返回PyTorch张量
        truncation=True,  # 截断
        return_token_type_ids=True,  # 区分不同句子或段落的类别标识
        return_special_tokens_mask=True,  # 返回特殊token位置的掩码（如[CLS],[SEP]）
    )
    return out['input_ids'], out['attention_mask'], out['token_type_ids'], torch.tensor(labels)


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


# 创建数据集
train_set = MyDataset(split='train')  # 训练集
train_loader = DataLoader(
    dataset=train_set,  # 数据集
    batch_size=200,  # 批次大小
    shuffle=True,  # 打乱数据
    drop_last=True,  # 丢弃最后一批次数据
    collate_fn=collate_fn
)

test_set = MyDataset(split='test')  # 测试集
test_loader = DataLoader(
    dataset=test_set,  # 数据集
    batch_size=200,  # 批次大小
    shuffle=False,  # 打乱数据
    drop_last=False,  # 丢弃最后一批次数据
    collate_fn=collate_fn
)

if __name__ == '__main__':
    model = DownStreamModel().to(device)  # 创建模型
    optimizer = torch.optim.AdamW(model.parameters())  # 优化器
    criterion = torch.nn.CrossEntropyLoss()  # 损失函数
    best_val_acc = 0  # 保存最好的准确率
    EPOCH = 5  # 训练轮次
    for epoch in range(EPOCH):  # 训练轮次
        for i, (input_ids, attention_mask, token_type_ids, labels) in enumerate(train_loader):  # 批次数据
            out = model(input_ids.to(device), attention_mask.to(device), token_type_ids.to(device))  # 模型输出
            loss = criterion(out, labels.to(device))  # 计算损失
            optimizer.zero_grad()  # 清空梯度
            loss.backward()  # 反向传播
            optimizer.step()  # 优化器更新参数
            # 每隔5个批次输出训练结果
            if i % 5 == 0:
                out = out.argmax(dim=1)  # 获取预测结果
                acc = (out == labels.to(device)).sum().item() / len(labels)  # 计算准确率
                print("EPOCH:{}--第{}批次--损失:{}--准确率:{}".format(epoch + 1, i + 1, loss.item(), acc))

        model.eval()
        all_test_acc = []  # 存储所有 Batch 的结果
        with torch.no_grad():
            for i, (input_ids, attention_mask, token_type_ids, labels) in enumerate(test_loader):
                out = model(input_ids.to(device), attention_mask.to(device), token_type_ids.to(device))
                out = out.argmax(dim=1)
                batch_acc = (out == labels.to(device)).sum().item() / len(labels)
                all_test_acc.append(batch_acc)  # 记录每个批次

            # --- 计算整个测试集的平均分 ---
            avg_test_acc = sum(all_test_acc) / len(all_test_acc)
            print(f"EPOCH {epoch + 1} 结束，测试集平均准确率: {avg_test_acc:.4f}")

            # --- 基于全局平均分保存模型 ---
            if avg_test_acc > best_val_acc:
                best_val_acc = avg_test_acc
                torch.save(model.state_dict(), os.path.join(config.model_path, 'best_model.pth'))
                print(f"！！！发现全局更优模型，保存中...")
