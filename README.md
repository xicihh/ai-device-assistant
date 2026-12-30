这是一个非常典型的「AI + 行业场景」最小可用作品（工业设备智能问答助手），目标非常明确：**链路完整、有技术亮点、可演示、能撑住 10 分钟讲解**
ai-device-assistant/
├── backend/                 # 后端 FastAPI 服务
│   ├── app/
│   │   ├── main.py          # 入口、路由总控
│   │   ├── api/             # 3 个业务查询接口
│   │   ├── llm/             # Function Calling + 大模型调用
│   │   ├── rag/             # 向量检索 + 文档处理
│   │   ├── verify/          # 后置幻觉校验
│   │   └── schemas/         # 数据模型
│   ├── data/                # 模拟数据 + 设备手册
│   ├── .env                 # 密钥配置
│   ├── requirements.txt     # 依赖
│   └── Dockerfile
├── frontend/                # Vue 前端
│   ├── src/
│   ├── Dockerfile
│   └── ...
└── docker-compose.yml

后端初始化
# 新建后端目录并进入
mkdir -p backend/app && cd backend

# 创建虚拟环境
python -m venv venv
# Windows: venv\Scripts\activate
source venv/bin/activate

# 安装核心依赖
pip install fastapi uvicorn python-dotenv httpx chromadb pydantic sse-starlette

启动后端：
uvicorn app.main:app --reload
新开终端测试：
curl "http://localhost:8000/api/device/status?device_id=DEV001"

## 阶段 2：Function Calling 全链路打通

**对应任务**：自然语言 → 结构化参数 → 数据
**完成标准**：一条 curl 跑通自然语言问答全链路

### 1. 定义 3 个函数的 Schema

新建 `backend/app/llm/functions.py`，严格按大模型工具调用格式写：

### 2. 大模型调用 + 函数执行逻辑

新建 `backend/app/llm/chat.py`：

### 3. 新增问答总接口

在 `backend/app/main.py` 追加：

curl.exe -X POST "http://localhost:8000/api/chat" `-H "Content-Type: application/json" `-d '{"query":"DEV001现在状态怎么样，温度多少"}'

## 阶段 3：最小版 RAG 实现

**对应任务**：500 字切块 / 重叠 50 /top3 召回
**完成标准**：能回答「这台设备怎么重启」并返回来源