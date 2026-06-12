from transformers import BertTokenizer
import config
import os

# 加载分词器
tokenizer = BertTokenizer.from_pretrained(os.path.join(config.model_path, 'Bert-base-chinese'))

# 准备测试文本
sentences = ['床前明月光，疑似地上霜，举头望明月，低头思故乡', '今天天气不错', '很开心']

# 批量编码句子
out = tokenizer(
    text=sentences,  # 输入的文本
    add_special_tokens=True,  # 添加特殊标记
    max_length=20,  # 最大长度
    padding='max_length',  # 填充
    return_attention_mask=True,  # 返回attention_mask，标记有效token位置的掩码
    return_tensors='pt',  # 返回PyTorch张量
    truncation=True,  # 截断
    return_token_type_ids=True,  # 区分不同句子或段落的类别标识
    return_special_tokens_mask=True,  # 返回特殊token位置的掩码（如[CLS],[SEP]）
)

for k, v in out.items():
    print(k, v)

# 解码文本数据
for i in range(len(sentences)):
    print(sentences[i] + '--解码后：', tokenizer.decode(out['input_ids'][i]))
