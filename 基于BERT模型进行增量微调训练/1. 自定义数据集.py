from datasets import load_dataset
from torch.utils.data import Dataset


class MyDataset(Dataset):
    def __init__(self, split):
        # 加载训练集
        train_dataset = load_dataset(path='csv', data_files='weibo_senti_8k_train.csv')
        # 加载测试集
        test_dataset = load_dataset(path='csv', data_files='weibo_senti_2k_test.csv')

        if split == 'train':
            self.data = train_dataset['train']
        elif split == 'test':
            self.data = test_dataset['train']

    # 获取数据集大小
    def __len__(self):
        return len(self.data)

    # 获取数据集的某个元素
    def __getitem__(self, index):
        sentence = self.data[index]['sentence']
        label = self.data[index]['label']
        return sentence, label


if __name__ == '__main__':
    train_dataset = MyDataset(split='train')
    test_dataset = MyDataset(split='test')
    print(train_dataset[0])
    print(test_dataset[0])
    print(len(train_dataset))
    print(len(test_dataset))
    for data in test_dataset:
        print(data)
