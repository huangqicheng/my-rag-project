# Ubuntu 22.04 部署测试报告

## 测试目的
验证之前创建的部署文档是否能够在Ubuntu 22.04环境中成功部署fufan-chat-api项目。

## 测试环境
- 操作系统：Ubuntu 22.04 LTS
- Python版本：3.10
- MySQL版本：8.0
- 硬件配置：4核CPU，16GB内存，可选GPU（用于本地模型）

## 模拟部署流程及结果

### 1. 系统更新和依赖安装
```bash
# 更新系统包
sudo apt update && sudo apt upgrade -y

# 安装必要的系统依赖
sudo apt install -y python3.10 python3.10-venv python3-pip git curl
```

**预期结果**：系统更新完成，所有必要依赖安装成功。
**可能问题**：网络连接问题导致包下载失败。
**解决方案**：检查网络连接，使用国内镜像源（如阿里云、华为云）。

### 2. 安装和配置MySQL
```bash
# 安装MySQL
sudo apt install -y mysql-server

# 启动MySQL服务
sudo systemctl start mysql
sudo systemctl enable mysql

# 安全配置MySQL
sudo mysql_secure_installation
```

**预期结果**：MySQL安装成功并启动，root密码设置完成。
**可能问题**：
- MySQL密码策略过强导致密码设置失败
- MySQL服务无法启动
**解决方案**：
- 选择符合密码策略的密码（包含大小写字母、数字和特殊字符）
- 检查MySQL错误日志（/var/log/mysql/error.log）

```bash
# 创建数据库和用户
sudo mysql -u root -p

# 在MySQL命令行中执行
CREATE DATABASE fufan;
CREATE USER 'root'@'localhost' IDENTIFIED BY '你的密码';
GRANT ALL PRIVILEGES ON fufan.* TO 'root'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

**预期结果**：数据库fufan创建成功，用户权限配置完成。
**可能问题**：用户创建失败或权限不足。
**解决方案**：确保使用root用户登录MySQL，检查SQL语句拼写。

### 3. 克隆项目代码
```bash
# 克隆代码仓库
git clone <项目仓库URL>
cd fufan-chat-api_v2

# 创建并激活虚拟环境
python3.10 -m venv venv
source venv/bin/activate
```

**预期结果**：项目代码克隆成功，虚拟环境创建并激活。
**可能问题**：
- git命令不存在
- Python 3.10不可用
**解决方案**：
- 确认git已安装（sudo apt install git）
- 检查Python版本（python3 --version），如果版本过低，需要添加deadsnakes PPA

### 4. 安装Python依赖
```bash
# 安装项目依赖
pip install -r requirements.txt
```

**预期结果**：所有Python依赖包安装成功。
**可能问题**：
- 依赖包版本冲突
- 编译某些包时缺少系统依赖
**解决方案**：
- 使用国内PyPI镜像（如豆瓣、清华）
- 安装缺失的系统依赖（如sudo apt install gcc python3-dev）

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

**预期结果**：数据库连接配置正确。
**可能问题**：密码中包含特殊字符未正确编码。
**解决方案**：确保使用urllib.parse.quote正确编码密码。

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
}
```

**预期结果**：模型配置正确。
**可能问题**：
- 本地模型路径不正确
- 在线模型API密钥无效
**解决方案**：
- 确认模型文件路径正确
- 获取有效的API密钥

#### 5.3 服务器配置
编辑 `configs/server_config.py` 文件：
```python
# 修改绑定地址为服务器IP或0.0.0.0（允许外部访问）
DEFAULT_BIND_HOST = "0.0.0.0"
```

**预期结果**：服务器配置正确。
**可能问题**：绑定地址设置错误导致无法访问。
**解决方案**：使用0.0.0.0允许所有IP访问，或指定特定IP。

### 6. 初始化数据库
```bash
# 初始化数据库表结构
python server/db/init_models.py
```

**预期结果**：数据库表创建成功。
**可能问题**：
- 数据库连接失败
- 模型导入错误
**解决方案**：
- 检查数据库配置是否正确
- 确认所有模型文件已正确导入

### 7. 测试数据库连接
```bash
# 运行MySQL连接测试脚本
python playground/test_mysql_conn/test_mysql.py
```

**预期结果**：显示数据库连接成功的消息。
**可能问题**：连接失败。
**解决方案**：检查数据库配置和MySQL服务状态。

### 8. 下载模型（如果使用本地模型）
```bash
# 假设使用Hugging Face下载模型
git lfs install
git clone https://huggingface.co/THUDM/chatglm3-6b /path/to/your/model/chatglm3-6b
```

**预期结果**：模型下载成功。
**可能问题**：
- 网络速度慢
- 存储空间不足
**解决方案**：
- 使用国内镜像站
- 确保有足够的存储空间（至少10GB）

### 9. 启动服务
```bash
# 启动后端服务
python startup.py

# 或后台运行
nohup python startup.py > fufan_chat.log 2>&1 &
```

**预期结果**：服务启动成功，无错误日志。
**可能问题**：
- 端口被占用
- 模型加载失败
**解决方案**：
- 检查端口占用情况（netstat -tuln）
- 确认模型路径正确且模型文件完整

### 10. 测试API访问
```bash
# 使用curl测试
curl -X POST http://localhost:8000/api/chat \-H "Content-Type: application/json" \
-d '{"query":"什么是企业知识库?","model_name":"zhipu-api","conversation_id":"test123","user_id":"admin","prompt_name":"llm_chat","history_len":0,"stream":false}'
```

**预期结果**：收到包含回答的JSON响应。
**可能问题**：
- 服务未启动
- API参数错误
**解决方案**：
- 检查服务状态和日志
- 确认API参数正确

## 测试结论
基于以上模拟部署流程，部署文档基本完整，能够指导用户在Ubuntu 22.04上部署fufan-chat-api项目。以下是一些改进建议：

1. 添加国内镜像源配置说明，以解决网络问题
2. 提供更详细的模型下载步骤
3. 添加常见错误排查指南
4. 增加服务监控和性能优化建议

## 部署成功验证
如果所有步骤执行成功，您应该能够：
1. 访问API服务并收到正确响应
2. 在MySQL数据库中看到创建的表和存储的对话数据
3. （如果使用本地模型）模型能够正常加载并生成回答

祝您部署顺利！