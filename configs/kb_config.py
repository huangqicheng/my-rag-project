
# 更新以下字段为你本地数据库的实际用户名、密码和数据库名
username = 'root'
hostname = '192.168.110.131'
database_name = 'fufan'

from urllib.parse import quote

# 使用 quote 函数对密码进行编码
password_encoded = quote('Snowball2019)&@(')

# 现在使用编码后的密码构建连接字符串
SQLALCHEMY_DATABASE_URI = f"mysql+asyncmy://{username}:{password_encoded}@{hostname}/{database_name}?charset=utf8mb4"


import os

# 知识库文件路径
KB_ROOT_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "knowledge_base")

# 向量模型配置
EMBEDDING_MODEL_NAME = "bge-large-zh-v1.5"
EMBEDDING_DEVICE = "cuda"

# LlamaIndex相关配置
LLAMAINDEX_CONFIG = {
    "chunk_size": 512,
    "chunk_overlap": 50,
    "separator": "\n\n",
}