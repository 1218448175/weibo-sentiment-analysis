# CLAUDE.md — 微博舆情数据分析系统

## 项目概述

一个基于 Flask 的微博舆情采集、情感分析与可视化展示系统。核心功能包括：
- 爬取微博热门时间线帖子和评论
- 使用 BERT-Chinese 微调模型进行情感二分类（正面/负面）
- Web 仪表盘展示舆情数据：词云、情感分析、IP 地域分布、热词追踪等
- 定时任务每日自动采集 + 手动触发 API

## 技术栈

| 层 | 技术 |
|---|---|
| Web 框架 | Flask 3.1 + Jinja2 |
| 数据库 | MySQL (PyMySQL 连接, SQLAlchemy ORM) |
| 爬虫 | Playwright (登录认证) + requests (API 调用) |
| NLP 分词 | jieba |
| 情感分析 | BERT-base-chinese (transformers + PyTorch) + SnowNLP |
| 词云 | wordcloud + matplotlib |
| 前端图表 | ECharts 6 (npm), Bootstrap 风格后台模板 |
| 定时任务 | Flask-APScheduler |
| Python | 3.11 |

## 项目结构

```
.
├── app.py                  # Flask 应用入口, 注册蓝图, 鉴权, APScheduler 定时/手动触发爬虫
├── config.py               # 全局配置 (SECRET_KEY, DB 连接, 模型路径)
├── requirements.txt        # Python 依赖
├── package.json            # 前端依赖 (echarts)
│
├── spider/                 # 爬虫模块
│   ├── spider_config.py    # 核心：Playwright 登录获取 Cookie/XSRF-TOKEN, session 管理, 403 自动重登
│   ├── arcType_spider.py   # 爬取微博分类列表 → arcType_data.csv
│   ├── article_spider.py   # 按分类爬取热门帖子 → articles_data.csv
│   ├── comment_spider.py   # 根据帖子 ID 爬取评论 → comments_data.csv
│   ├── spider_module.py    # 流水线编排：爬取 → 清洗 → BERT 情感分析 → 入库 (供 app.py 调用)
│   ├── main.py             # 旧版独立入口 (爬取 + 入库, 无情感分析)
│   └── test.py             # 手动测试脚本 (硬编码 Cookie 调试 API)
│
├── dao/                    # 数据访问层 (PyMySQL 原生 SQL)
│   ├── articleDao.py       # t_article 表：总数/点赞排行/类别统计/7天趋势/按类别查询
│   ├── commentDao.py       # t_comment 表：全部评论/TOP50用户/7天趋势/热词搜索
│   └── userDao.py          # t_user 表：登录/注册/查重
│
├── entity/                 # 数据实体
│   └── userModel.py        # User 类 (id, username, password, create_time)
│
├── view/                   # Flask Blueprint 视图层 (MVC 的 Controller)
│   ├── user/user.py        # /user 蓝图：login, register, logout (session 管理)
│   ├── page/page.py        # /page 蓝图：各分析页面路由 (home, hotWord, sentimentAnalysis 等)
│   └── */templates/        # 各蓝图对应的 Jinja2 模板目录
│
├── fenci/                  # 中文分词 + 词频统计
│   ├── articleFenci.py     # 对帖子内容分词 → article_fre.csv
│   ├── commentFenci.py     # 对评论内容分词 → comment_fre.csv
│   └── stopWords.txt       # 停用词表
│
├── llm/                    # 大模型情感分析
│   ├── weibo.py            # 使用 HuggingFace AutoModel 加载 BERT 直接推理
│   ├── weibo_train.py      # 加载自定义训练的 DownStreamModel (BERT + Linear(768,2))
│   └── (weibo_senti_*.csv) # 微博情感训练/测试数据集 (8k train, 2k test)
│
├── model/Bert-base-chinese/  # BERT 预训练模型文件
│   ├── config.json         # 12层 768维 BERT (BertForMaskedLM 架构)
│   ├── tokenizer.json / tokenizer_config.json / vocab.txt
│   └── best_model.pth      # 增量微调后的模型权重 (下游二分类头)
│
├── 基于BERT模型进行增量微调训练/  # BERT 微调训练脚本
│   ├── 1. 自定义数据集.py    # Dataset 类加载 weibo_senti CSV
│   ├── 2. 编码.py            # tokenizer 编码演示
│   ├── 3. 定义增量模型.py     # BertModel(冻结) + Linear(768,2) 下游头
│   └── 4. 训练模型.py        # 完整训练循环, batch_size=200, epoch=5
│
├── util/                   # 工具类
│   ├── dbUtil.py           # PyMySQL 连接/关闭封装
│   ├── wordcloudUtil.py    # 词云生成 (WordCloud + matplotlib → static 目录)
│   ├── stringUtil.py       # 文本清洗 (去 HTML, URL, 特殊字符)
│   ├── md5Util.py          # MD5 加解密 (用户密码)
│   └── mapUtil.py          # 中国省份城市映射表
│
├── static/                 # 前端静态资源 (CSS/JS/图片/字体)
│   ├── css/                # backend.css, main.css 等
│   ├── js/                 # echarts.min.js, chart-custom.js 等
│   └── picture/            # logo 等
│
├── templates/              # 全局 Jinja2 模板
│   └── 404.html
│
└── wordcloud/              # 词云测试
    └── wordcloudTest.py
```

## 数据库表结构

| 表名 | 用途 | 关键字段 |
|---|---|---|
| `t_article` | 微博帖子 | id, text_raw, reposts_count, comments_count, attitudes_count, region_name, created_at, articleType, articleUrl, authorId, authorName, authorHomeUrl, sentiment_label |
| `t_comment` | 评论 | id, text, created_at, source, like_counts, articleId, userId, userName, gender, userHomeUrl, sentiment_label |
| `t_user` | 系统用户 | id, username, password(MD5), create_time |

## 核心数据流

```
微博 API (weibo.com/ajax/*)
  │
  ├─ arcType_spider → arcType_data.csv (分类列表)
  │
  ├─ article_spider → articles_data.csv (帖子)
  │     │
  │     └─ comment_spider → comments_data.csv (评论)
  │
  └─ spider_module.run_spider_pipeline()
       │
       ├─ 1. arcType → 2. articles → 3. comments (爬取)
       ├─ 4. dataClean (Pandas 清洗去重)
       ├─ 5. BERT check_data_batch (批量情感分析, batch_size=64)
       ├─ 6. temp table → ON DUPLICATE KEY UPDATE → drop temp (入库)
       └─ 7. 清理本地 CSV
```

## 运行方式

```bash
# 安装依赖
pip install -r requirements.txt
npm install

# 启动 Flask (开发模式)
python app.py

# 爬虫流水线 (独立测试)
python spider/spider_module.py

# 词频统计 (独立运行)
python fenci/articleFenci.py
python fenci/commentFenci.py
```

## 关键注意事项

1. **爬虫认证**：`spider_config.py` 使用 Playwright 启动浏览器手动扫码登录，获取 `SUB` 和 `XSRF-TOKEN` Cookie。遇到 403 会自动触发重新登录。
2. **BERT 模型**：使用增量微调策略 — 冻结 BERT 底层参数，仅训练全连接层 `Linear(768, 2)`。预训练权重在 `model/Bert-base-chinese/`（仅含 config/vocab/tokenizer，不含 pytorch_model.bin），微调权重在 `best_model.pth`。
3. **数据库**：使用 `db_weibo2`，配置在 `config.py`。`spider_module.py` 写入时会自动加入 `sentiment_label` 列。
4. **前端**：ECharts CDN 方式加载，侧边栏通过 `base.html` 的 Jinja2 模板继承。页面每 5 分钟 AJAX 轮询首页数据。
5. **定时任务**：APScheduler 配置为每天 00:00 执行爬虫流水线，同时提供 `/api/trigger_spider` POST 接口供手动触发。
6. **停用词/分词**：`fenci/stopWords.txt` 为停用词表，jieba 默认分词 + 长度>1 + 非纯数字的过滤策略。
