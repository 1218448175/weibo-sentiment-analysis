# 微博舆情数据分析系统

> 基于 Flask + BERT 的微博舆情采集、情感分析与可视化展示平台

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.1+-green.svg)](https://flask.palletsprojects.com/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.x-orange.svg)](https://pytorch.org/)
[![ECharts](https://img.shields.io/badge/ECharts-6.x-red.svg)](https://echarts.apache.org/)

## ✨ 核心特性

- 🕷️ **自动爬虫** — Playwright 模拟登录 + requests API 调用，自动采集微博热门帖子与评论
- 🤖 **BERT 情感分析** — 基于 BERT-base-chinese 增量微调模型，批量推理进行正负面情感二分类
- ☁️ **词云可视化** — jieba 中文分词 + wordcloud 生成帖子/评论/用户多维词云图
- 📊 **数据仪表盘** — ECharts 交互图表：7天趋势、IP 地域分布、热词追踪、情感占比饼图
- 🗺️ **IP 地域分析** — 帖子/评论 IP 归属地统计，中国地图可视化展示
- ⏰ **定时采集** — APScheduler 每天 00:00 自动执行爬虫流水线，支持手动触发 API
- 🔐 **用户认证** — Session 登录/注册鉴权，MD5 密码加密存储

## 🛠️ 技术栈

| 层级 | 技术 |
|------|------|
| Web 框架 | Flask 3.1 + Jinja2 |
| 数据库 | MySQL 8.x (PyMySQL + SQLAlchemy ORM) |
| 爬虫 | Playwright (登录认证) + requests (API 调用) |
| NLP 分词 | jieba 0.42 |
| 情感分析 | BERT-base-chinese (transformers + PyTorch) + SnowNLP |
| 词云 | wordcloud 1.9 + matplotlib |
| 前端图表 | ECharts 6.x (CDN), Bootstrap 后台模板 |
| 定时任务 | Flask-APScheduler |
| Python | 3.11 |

## 🚀 快速开始

### 环境要求

- Python 3.11+
- MySQL 8.x（需预先创建数据库 `db_weibo2`）
- Node.js（用于安装 ECharts 前端依赖）

### 安装和启动

#### Windows 环境

```powershell
# 1. 克隆项目
git clone <repository_url>
cd weiboNlpProject

# 2. 创建虚拟环境并安装 Python 依赖
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# 3. 安装前端依赖
npm install

# 4. 配置数据库
# 编辑 config.py，修改 DB_HOST / DB_PORT / DB_USER / DB_PASSWORD / DB_DATABASE
notepad config.py

# 5. 初始化数据库
# 在 MySQL 中执行以下 SQL 建表（参考下方"数据库结构"章节）

# 6. 启动 Flask 服务
python app.py

# 7. 首次使用需登录微博
# 启动后，爬虫会自动弹出 Playwright 浏览器窗口，扫码登录微博获取 Cookie
```

#### Linux/macOS 环境

```bash
# 1. 克隆项目
git clone <repository_url>
cd weiboNlpProject

# 2. 创建虚拟环境并安装依赖
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
npm install

# 3. 编辑配置文件
vim config.py  # 修改数据库连接信息

# 4. 启动服务
python app.py
```

### 访问服务

- **Web 界面**: http://localhost:5000
- **登录页**: http://localhost:5000/user/login
- **手动触发爬虫 API**: `POST /api/trigger_spider`

## 📡 API 接口

| 功能 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 首页仪表盘 | GET | `/page/home` | 主数据概览页面 |
| 首页 AJAX 数据 | GET | `/page/homePageData` | 每 5 分钟轮询刷新 |
| 热词分析 | GET | `/page/hotWord` | 热词搜索与趋势 |
| 帖子数据 | GET | `/page/articleData` | 全部帖子浏览 |
| 帖子分析 | GET | `/page/articleDataAnalysis` | 点赞/评论/转发分布 |
| 评论分析 | GET | `/page/commentDataAnalysis` | 评论点赞/性别分布 |
| 情感分析 | GET | `/page/sentimentAnalysis` | 正负面情感统计 |
| IP 地域 | GET | `/page/ipDataAnalysis` | 中国地图 IP 分布 |
| 帖子词云 | GET | `/page/articleCloud` | 帖子内容词云 |
| 评论词云 | GET | `/page/commentCloud` | 评论内容词云 |
| 用户词云 | GET | `/page/commentUserCloud` | 高频评论用户词云 |
| 手动爬虫 | POST | `/api/trigger_spider` | 手动触发爬虫流水线 |
| 用户登录 | GET/POST | `/user/login` | 系统登录 |
| 用户注册 | GET/POST | `/user/register` | 账号注册 |
| 用户退出 | GET | `/user/logout` | 安全退出 |

### 使用示例

```bash
# 手动触发爬虫采集
curl -X POST "http://localhost:5000/api/trigger_spider"

# 用户登录
curl -X POST "http://localhost:5000/user/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=123456"

# 获取首页数据
curl -X GET "http://localhost:5000/page/homePageData"
```

## 📁 项目结构

```
weiboNlpProject/
├── app.py                          # Flask 应用入口, 蓝图注册, APScheduler 定时/手动触发爬虫
├── config.py                       # 全局配置 (SECRET_KEY, DB 连接, 模型路径)
├── requirements.txt                # Python 依赖
├── package.json                    # 前端依赖 (ECharts 6.x)
│
├── spider/                         # 爬虫模块
│   ├── spider_config.py            # Playwright 登录, Cookie/XSRF-TOKEN 管理, 403 自动重登
│   ├── arcType_spider.py           # 爬取微博分类列表 → arcType_data.csv
│   ├── article_spider.py           # 按分类爬取热门帖子 → articles_data.csv
│   ├── comment_spider.py           # 根据帖子 ID 爬取评论 → comments_data.csv
│   ├── spider_module.py            # 流水线编排：爬取 → 清洗 → BERT 情感分析 → 入库
│   ├── main.py                     # 旧版独立入口 (爬取 + 入库, 无情感分析)
│   └── test.py                     # 手动测试脚本 (硬编码 Cookie 调试 API)
│
├── dao/                            # 数据访问层 (PyMySQL 原生 SQL)
│   ├── articleDao.py               # t_article 表：CRUD / 统计 / 7天趋势 / 分类查询
│   ├── commentDao.py               # t_comment 表：热词搜索 / 用户排行 / 7天趋势
│   └── userDao.py                  # t_user 表：登录 / 注册 / 查重
│
├── entity/                         # 数据实体
│   └── userModel.py                # User 类 (id, username, password, create_time)
│
├── view/                           # Flask Blueprint 视图层
│   ├── user/user.py                # /user 蓝图：login, register, logout (Session 鉴权)
│   ├── user/templates/             # 登录/注册页面模板
│   ├── page/page.py                # /page 蓝图：各分析页面路由 (home, hotWord, sentiment 等)
│   └── page/templates/             # 后台仪表盘页面模板 (ECharts 图表)
│
├── fenci/                          # 中文分词 + 词频统计
│   ├── articleFenci.py             # 对帖子内容分词 → article_fre.csv
│   ├── commentFenci.py             # 对评论内容分词 → comment_fre.csv
│   └── stopWords.txt               # 停用词表
│
├── llm/                            # BERT 大模型情感分析
│   ├── weibo.py                    # 使用 HuggingFace AutoModel 加载 BERT 直接推理
│   ├── weibo_train.py              # 下游模型 DownStreamModel (BERT + Linear(768,2)) + 批量推理
│   └── weibo_senti_*.csv           # 微博情感训练/测试数据集 (8k train, 2k test)
│
├── model/Bert-base-chinese/        # BERT 预训练模型文件
│   ├── config.json                 # BERT-base 12层 768维配置
│   ├── tokenizer.json / vocab.txt  # 中文词表与分词器
│   └── best_model.pth              # 增量微调后的下游分类头权重
│
├── util/                           # 工具类
│   ├── dbUtil.py                   # PyMySQL 连接/关闭封装
│   ├── wordcloudUtil.py            # 词云生成 (WordCloud + matplotlib → static 目录)
│   ├── stringUtil.py               # 文本清洗 (去 HTML / URL / 特殊字符)
│   ├── md5Util.py                  # MD5 加解密 (用户密码)
│   └── mapUtil.py                  # 中国省份城市映射表
│
├── static/                         # 前端静态资源
│   ├── css/                        # backend.css, main.css 等
│   ├── js/                         # echarts.min.js, chart-custom.js 等
│   ├── picture/                    # logo 图片
│   └── STHUPO.TTF                  # 词云中文字体
│
├── templates/                      # 全局 Jinja2 模板
│   └── 404.html
│
├── wordcloud/                      # 词云测试
│   └── wordcloudTest.py
│
└── 基于BERT模型进行增量微调训练/      # BERT 微调训练脚本 (教学用)
    ├── 1. 自定义数据集.py
    ├── 2. 编码.py
    ├── 3. 定义增量模型.py
    └── 4. 训练模型.py
```

## ⚙️ 配置说明

通过 `config.py` 文件配置：

```python
# Flask 配置
SECRET_KEY = 'your-secret-key'

# 数据库配置 (PyMySQL 连接参数)
DB_HOST = 'localhost'
DB_PORT = 3306
DB_USER = 'root'
DB_PASSWORD = 'your-password'
DB_DATABASE = 'db_weibo2'
```

## 🗄️ 数据库结构

| 表名 | 用途 | 关键字段 |
|------|------|----------|
| `t_article` | 微博帖子 | id, text_raw, reposts_count, comments_count, attitudes_count, region_name, created_at, articleType, articleUrl, authorId, authorName, authorHomeUrl, sentiment_label |
| `t_comment` | 评论数据 | id, text, created_at, source, like_counts, articleId, userId, userName, gender, userHomeUrl, sentiment_label |
| `t_user` | 系统用户 | id, username, password(MD5), create_time |

### 建表 SQL

```sql
CREATE DATABASE IF NOT EXISTS db_weibo2 DEFAULT CHARSET utf8mb4;

-- 微博帖子表
CREATE TABLE t_article (
    id VARCHAR(50) PRIMARY KEY,
    text_raw TEXT,
    reposts_count INT DEFAULT 0,
    comments_count INT DEFAULT 0,
    attitudes_count INT DEFAULT 0,
    region_name VARCHAR(100),
    created_at DATETIME,
    articleType VARCHAR(50),
    articleUrl VARCHAR(500),
    authorId VARCHAR(50),
    authorName VARCHAR(100),
    authorHomeUrl VARCHAR(500),
    sentiment_label VARCHAR(10)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 微博评论表
CREATE TABLE t_comment (
    id VARCHAR(50) PRIMARY KEY,
    text TEXT,
    created_at DATETIME,
    source VARCHAR(100),
    like_counts INT DEFAULT 0,
    articleId VARCHAR(50),
    userId VARCHAR(50),
    userName VARCHAR(100),
    gender VARCHAR(10),
    userHomeUrl VARCHAR(500),
    sentiment_label VARCHAR(10)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 系统用户表
CREATE TABLE t_user (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(64) NOT NULL,
    create_time DATETIME
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

## 🎯 核心数据流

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
       ├─ 6. temp table → ON DUPLICATE KEY UPDATE → drop temp (增量入库)
       └─ 7. 清理本地 CSV
```

## 🤖 BERT 情感分析

### 模型架构

采用 **增量微调** 策略：冻结 BERT-base-chinese 底层 12 层 Transformer 参数，仅训练下游全连接分类头 `Linear(768, 2)`。

```
输入文本 → BERT Tokenizer → BERT Encoder (冻结) → [CLS] 768维 → Linear(768, 2) → 正面/负面
```

### 推理流程

```python
from llm.weibo_train import check_data_batch

texts = ["今天心情不错", "服务太差了"]
results = check_data_batch(texts, batch_size=64)
# results → ['正面', '负面']
```

## 📊 前端功能页面

| 页面 | 路由 | 功能 |
|------|------|------|
| 首页仪表盘 | `/page/home` | 帖子/评论 7 天趋势、分类饼图、Top 用户词云 |
| 热词分析 | `/page/hotWord` | 热词搜索、含热词评论趋势、情感标签 |
| 帖子数据 | `/page/articleData` | 全部帖子列表（含情感标签） |
| 帖子分析 | `/page/articleDataAnalysis` | 按类别分析点赞/评论/转发分布 |
| 评论分析 | `/page/commentDataAnalysis` | 评论点赞区间分布、性别比例饼图 |
| 情感分析 | `/page/sentimentAnalysis` | 正负面饼图、热词条形图、矩形树图 |
| IP 地域 | `/page/ipDataAnalysis` | ECharts 中国地图，帖子/评论双维度 IP 分布 |
| 帖子词云 | `/page/articleCloud` | 帖子高频词词云图 |
| 评论词云 | `/page/commentCloud` | 评论高频词词云图 |
| 用户词云 | `/page/commentUserCloud` | 高频评论用户词云图 |

## 🌐 爬虫认证机制

系统使用 Playwright 启动 Chromium 浏览器，通过手动扫码登录微博，自动提取 `SUB` 和 `XSRF-TOKEN` Cookie。关键设计：

1. **首次登录**: 启动浏览器 → 用户扫码 → 检测到 Cookie 就绪 → 更新全局 headers
2. **403 自动重登**: API 返回 403 时自动触发重新登录流程
3. **Session 复用**: requests.Session 持久化 Cookie，减少重复登录

## ⏰ 定时任务

通过 Flask-APScheduler 管理：

| 任务 | 触发方式 | 说明 |
|------|----------|------|
| 每日采集 | Cron `0 0 * * *` | 每天 00:00 自动执行爬虫流水线 |
| 手动采集 | POST API | 前端按钮触发，立即执行一次 |

## 🔄 分词与词频统计

```bash
# 对帖子内容分词统计
python fenci/articleFenci.py

# 对评论内容分词统计
python fenci/commentFenci.py
```

分词策略：jieba 精确模式 → 过滤长度 ≤1 → 过滤停用词 → 过滤纯数字 → Counter.most_common 排序。

## 🐛 常见问题

### 爬虫相关

**1. 触发 403 或被限流**

爬虫已内置 403 自动重登机制。若持续失败，可能是 Cookie 过期，删除浏览器数据后重新扫码登录。

**2. Playwright 浏览器无法启动**

```powershell
# 安装 Playwright 浏览器
playwright install chromium
```

### 数据库相关

**3. 数据库连接失败**

```powershell
# 检查 MySQL 服务是否运行
net start mysql

# 检查 config.py 中的连接信息
# 确保数据库 db_weibo2 已创建
```

### 模型相关

**4. BERT 模型加载失败**

确保 `model/Bert-base-chinese/` 目录包含以下文件：
- `config.json` — 模型配置
- `tokenizer.json` / `vocab.txt` — 分词器
- `best_model.pth` — 微调权重（下游分类头）

> 完整预训练权重文件 (`pytorch_model.bin`) 约 400MB，需单独下载放入该目录。

### 词云相关

**5. 词云中文乱码**

确保 `static/STHUPO.TTF` 字体文件存在，或替换为系统支持的中文字体。

## 📝 开发指南

### 独立运行各模块

```bash
# 爬虫流水线 (完整流程)
python spider/spider_module.py

# 词频统计
python fenci/articleFenci.py
python fenci/commentFenci.py

# BERT 情感推理测试
python llm/weibo_train.py

# 词云测试
python wordcloud/wordcloudTest.py
```

### 项目依赖

```bash
# Python
pip install -r requirements.txt

# Node.js (前端 ECharts)
npm install
```

## 📚 参考资源

- [Flask 文档](https://flask.palletsprojects.com/)
- [Transformers 文档](https://huggingface.co/docs/transformers)
- [BERT-base-chinese 模型](https://huggingface.co/google-bert/bert-base-chinese)
- [ECharts 文档](https://echarts.apache.org/zh/index.html)
- [Playwright 文档](https://playwright.dev/python/)
- [jieba 分词](https://github.com/fxsjy/jieba)
