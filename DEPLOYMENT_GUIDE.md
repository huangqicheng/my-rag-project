# Ubuntu 22.04 部署指南

## 项目概述
这是一个名为fufan-chat-api的后端服务，用于企业知识库文档问答系统。基于FastChat构建，支持多种大模型（包括本地模型如chatglm3-6b和在线API模型如zhipu-api），并使用MySQL数据库存储对话历史和用户信息。

## 前提条件
- Ubuntu 22.04操作系统
- Python 3.10或更高版本
- MySQL数据库
- （可选）GPU支持（如果要运行本地大模型）

## 部署步骤

### 1. 更新系统和安装依赖
```bash
# 更新系统包
sudo apt update && sudo apt upgrade -y

# 安装必要的系统依赖
sudo apt install -y python3.10 python3.10-venv python3-pip git curl
```

### 2. 安装和配置MySQL
```bash
# 安装MySQL
sudo apt install -y mysql-server

# 启动MySQL服务
sudo systemctl start mysql

sudo systemctl enable mysql

# 安全配置MySQL
sudo mysql_secure_installation

# 创建数据库和用户
sudo mysql -u root -p

# 在MySQL命令行中执行
CREATE DATABASE fufan;
CREATE USER 'root'@'localhost' IDENTIFIED BY '你的密码';
GRANT ALL PRIVILEGES ON fufan.* TO 'root'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### 3. 克隆项目代码
```bash
# 克隆代码仓库
git clone <项目仓库URL>
cd fufan-chat-api_v2

# 创建并激活虚拟环境
python3.10 -m venv venv
source venv/bin/activate
```

### 4. 安装Python依赖
```bash
# 安装项目依赖
pip install -r requirements.txt
```

### 5. 配置项目参数

#### 5.1 数据库配置
编辑 `configs/kb_config.py` 文件：
```python
# 更新以下字段为你本地数据库的实际用户名、密码和数据库名
username = 'root'
hostname = 'localhost'
database_name = 'fufan'

from urllib.parse import quote

# 使用 quote 函数对密码进行编码
password_encoded = quote('你的密码')

# 现在使用编码后的密码构建连接字符串
SQLALCHEMY_DATABASE_URI = f"mysql+asyncmy://{username}:{password_encoded}@{hostname}/{database_name}?charset=utf8mb4"
```

#### 5.2 模型配置
编辑 `configs/model_config.py` 文件：
```python
# 修改模型列表，根据需要选择本地模型或在线模型
LLM_MODELS = ["chatglm3-6b", "zhipu-api"]

# 配置模型路径（如果使用本地模型）
MODEL_PATH = {
    "local_model": {
        "chatglm3-6b": "/path/to/your/model/chatglm3-6b",
    },
    "embed_model": {
        "bge-large-zh-v1.5": "/path/to/your/model/bge-large-zh-v1.5",
    },
}

# 配置在线模型API密钥
ONLINE_LLM_MODEL = {
    "zhipu-api": {
        "api_key": "你的智谱API密钥",
        "version": "glm-4",
        "provider": "ChatGLMWorker",
    },
    # 其他在线模型配置...
}
```

#### 5.3 服务器配置
编辑 `configs/server_config.py` 文件：
```python
# 修改绑定地址为服务器IP或0.0.0.0（允许外部访问）
DEFAULT_BIND_HOST = "0.0.0.0"

# 其他配置保持不变
```

### 6. 初始化数据库
```bash
# 初始化数据库表结构
python server/db/init_models.py
```

### 7. 测试数据库连接（可选）
```bash
# 运行MySQL连接测试脚本
python playground/test_mysql_conn/test_mysql.py
```

如果测试成功，将显示数据库连接成功的消息。

### 8. 下载模型（如果使用本地模型）
如果计划使用本地大模型（如chatglm3-6b），需要从模型仓库下载模型权重到指定路径。

### 9. 启动服务
```bash
# 启动后端服务
python startup.py

# 如果需要后台运行，可以使用nohup
nohup python startup.py > fufan_chat.log 2>&1 &
```

## 服务管理

### 启动服务
```bash
# 启动后端服务
python startup.py

# 如果需要后台运行，可以使用nohup
nohup python startup.py > fufan_chat.log 2>&1 &
```

### 停止服务
```bash
# 如果是前台运行，直接按Ctrl+C停止

# 如果是后台运行，查找进程并终止
ps -ef | grep startup.py
kill -9 <进程ID>
```

### 查看日志
```bash
# 查看服务日志
cat fufan_chat.log

# 实时查看日志
 tail -f fufan_chat.log
```

## 服务访问与测试
服务启动后，可以通过以下方式访问和测试API：

### API地址
- 基础URL: http://服务器IP:8000
- 聊天接口: http://服务器IP:8000/api/chat

### 使用curl测试
```bash
# 使用curl发送POST请求
curl -X POST http://服务器IP:8000/api/chat \-H "Content-Type: application/json" \
-d '{"query":"什么是企业知识库?","model_name":"zhipu-api","conversation_id":"test123","user_id":"admin","prompt_name":"llm_chat","history_len":0,"stream":false}'
```

### 使用Postman测试
1. 打开Postman并创建一个新的POST请求
2. 输入URL: http://服务器IP:8000/api/chat
3. 设置Headers: Content-Type = application/json
4. 在Body中输入以下JSON:
```json
{
    "query": "什么是企业知识库?",
    "model_name": "zhipu-api",
    "conversation_id": "test123",
    "user_id": "admin",
    "prompt_name": "llm_chat",
    "history_len": 0,
    "stream": false
}
```
5. 点击发送按钮，查看响应

### 预期响应
成功的响应应该类似于：
```json
{
    "code": 200,
    "msg": "success",
    "data": {
        "response": "企业知识库是一个集中存储、管理和分享企业内部知识的系统...",
        "conversation_id": "test123",
        "history": []
    }
}
```

## 防火墙配置
为了允许外部访问服务，需要配置防火墙开放相关端口：
```bash
# 开放8000端口（API服务）
sudo ufw allow 8000

# 开放20000-20002端口（FastChat相关服务）
sudo ufw allow 20000:20002/tcp

# 启用防火墙
 sudo ufw enable
```

## 常见问题
1. **端口占用**：确保配置的端口（8000, 20000, 20001, 20002等）没有被其他服务占用
2. **数据库连接失败**：检查数据库配置是否正确，确保MySQL服务正常运行
3. **模型加载失败**：对于本地模型，确保模型路径正确且模型文件完整；对于在线模型，确保API密钥有效
4. **依赖安装问题**：如果遇到依赖安装失败，可以尝试更新pip或使用国内镜像源

## 虚拟环境管理
```bash
# 激活虚拟环境
source venv/bin/activate

# 退出虚拟环境
deactivate

# 安装新的依赖包
pip install <包名>

# 冻结当前依赖版本
pip freeze > requirements.txt
```

## 设置服务自启动（可选）
为了让服务在服务器重启后自动启动，可以创建一个systemd服务：
```bash
# 创建服务文件
sudo nano /etc/systemd/system/fufan-chat.service
```

在文件中添加以下内容：
```ini
[Unit]
Description=Fufan Chat API Service
After=network.target mysql.service

[Service]
User=ubuntu
Group=ubuntu
WorkingDirectory=/path/to/fufan-chat-api_v2
ExecStart=/path/to/fufan-chat-api_v2/venv/bin/python /path/to/fufan-chat-api_v2/startup.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

保存文件后，执行以下命令：
```bash
# 重新加载systemd配置
sudo systemctl daemon-reload

# 启用服务自启动
sudo systemctl enable fufan-chat.service

# 启动服务
sudo systemctl start fufan-chat.service

# 查看服务状态
sudo systemctl status fufan-chat.service
```

## 注意事项
- 首次部署建议在测试环境验证通过后再部署到生产环境
- 生产环境建议配置HTTPS和适当的防火墙规则
- 定期备份数据库以防止数据丢失
- 对于GPU加速，确保已安装适当的CUDA驱动和cuDNN库
- 如使用systemd服务，确保路径和用户设置正确
- 定期更新依赖包以修复安全漏洞