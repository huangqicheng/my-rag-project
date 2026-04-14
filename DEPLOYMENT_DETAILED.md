# fufan-chat-api 详细部署指南

## 1. 系统准备

### 1.1 更新系统和安装依赖
确保系统为 Ubuntu 22.04，并执行以下命令：
```bash
# 更新系统包
sudo apt update && sudo apt upgrade -y

# 安装必要的系统依赖
sudo apt install -y python3.10 python3.10-venv python3-pip git curl
```

### 1.2 安装和配置 MySQL
```bash
# 安装 MySQL
sudo apt install -y mysql-server

# 启动 MySQL 服务
sudo systemctl start mysql
sudo systemctl enable mysql

# 安全配置 MySQL
sudo mysql_secure_installation

# 创建数据库和用户
sudo mysql -u root -p

# 在 MySQL 命令行中执行以下 SQL 语句
CREATE DATABASE fufan;
CREATE USER 'root'@'localhost' IDENTIFIED BY '你的密码';
GRANT ALL PRIVILEGES ON fufan.* TO 'root'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

## 2. 项目准备

### 2.1 克隆项目代码
```bash
# 克隆代码仓库
git clone <项目仓库URL>
cd fufan-chat-api_v2

# 创建并激活虚拟环境
python3.10 -m venv venv
source venv/bin/activate
```

### 2.2 安装 Python 依赖
```bash
# 安装项目依赖
pip install -r requirements.txt
```

## 3. 项目配置

### 3.1 数据库配置
编辑 `configs/kb_config.py` 文件，更新以下字段：
```python
username = 'root'
hostname = 'localhost'
database_name = 'fufan'

from urllib.parse import quote
password_encoded = quote('你的密码')
SQLALCHEMY_DATABASE_URI = f"mysql+asyncmy://{username}:{password_encoded}@{hostname}/{database_name}?charset=utf8mb4"
```

### 3.2 模型配置
编辑 `configs/model_config.py` 文件，配置模型路径和 API 密钥：
```python
LLM_MODELS = ["chatglm3-6b", "zhipu-api"]
MODEL_PATH = {
    "local_model": {
        "chatglm3-6b": "/path/to/your/model/chatglm3-6b",
    },
}
ONLINE_LLM_MODEL = {
    "zhipu-api": {
        "api_key": "你的智谱API密钥",
        "version": "glm-4",
        "provider": "ChatGLMWorker",
    },
}
```

### 3.3 服务器配置
编辑 `configs/server_config.py` 文件，设置绑定地址：
```python
DEFAULT_BIND_HOST = "0.0.0.0"
```

## 4. 数据库初始化
```bash
# 初始化数据库表结构
python server/db/init_models.py
```

## 5. 模型下载（可选）
如果使用本地模型，下载模型文件：
```bash
git lfs install
git clone https://huggingface.co/THUDM/chatglm3-6b /path/to/your/model/chatglm3-6b
```

## 6. 启动服务
```bash
# 启动后端服务
python startup.py

# 后台运行
nohup python startup.py > fufan_chat.log 2>&1 &
```

## 7. 测试服务
使用 `curl` 或 Postman 测试 API 接口：
```bash
curl -X POST http://localhost:8000/api/chat \
-H "Content-Type: application/json" \
-d '{"query":"什么是企业知识库?","model_name":"zhipu-api","conversation_id":"test123","user_id":"admin","prompt_name":"llm_chat","history_len":0,"stream":false}'
```

## 8. 常见问题
1. **端口占用**：检查端口是否被其他服务占用。
2. **数据库连接失败**：确认 MySQL 服务正常运行且配置正确。
3. **模型加载失败**：检查模型路径或 API 密钥是否有效。

## 9. 后续建议
- 配置 HTTPS 提升安全性。
- 添加服务监控和日志分析工具。