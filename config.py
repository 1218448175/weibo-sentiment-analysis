# ==========================================
# 全局配置文件
# 集中管理所有环境相关的配置项，避免硬编码分散在各模块中
# ==========================================

# --- 项目基础路径 ---
import os

# 模型文件存放路径
model_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'model')

# --- Flask 配置 ---
SECRET_KEY = '819924zxc'

# --- 数据库配置 (PyMySQL 连接参数) ---
DB_HOST = 'localhost'
DB_PORT = 3306
DB_USER = 'root'
DB_PASSWORD = '819924zxc'
DB_DATABASE = 'db_weibo2'

# --- 数据库连接 URL (SQLAlchemy 格式) ---
DB_URL = f'mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_DATABASE}?charset=utf8mb4'
