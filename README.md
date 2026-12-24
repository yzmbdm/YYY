# 智能实验室预约系统（FastAPI + LangGraph）

按 B 站课程《【AI项目实战】FastAPI + LangGraph 从零开发智能实验室预约系统》的完整路线实现的全栈项目：业务系统 → AI 对话 → RAG → Tool Calling → LangGraph Agent → SSE 过程可见。

## 技术栈

| 端 | 技术 |
| --- | --- |
| 前端 | Vue 3 · Vite · Element Plus · Axios · Vue Router · Pinia |
| 后端 | Python · FastAPI · SQLAlchemy · JWT · Pydantic |
| 数据库 | SQLite（默认零配置）/ MySQL 8.0（可选） |
| AI | LangChain · ChromaDB（可降级本地向量）· RAG · Tool Calling · LangGraph · SSE |

## 目录结构

```
lab-agent/
├── backend/
│   ├── app/
│   │   ├── api/            # 认证、用户、实验室、设备、预约、上传、AI 对话
│   │   ├── ai/             # llm / rag / tools / graph + knowledge 知识库文档
│   │   ├── core/           # 统一响应、异常处理、JWT 安全
│   │   ├── utils/          # 预约校验与创建（API 与 Agent 共用）
│   │   ├── config.py / database.py / models.py / schemas.py / seed.py / main.py
│   │   └── ...
│   ├── sql/lab_agent.sql   # MySQL 建表脚本
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    └── src/                # views / layouts / router / stores / api / styles
```

## 快速启动

### 1. 后端

```bash
cd backend
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env        # Windows 可手动复制并改名
python run.py
```

后端地址：`http://localhost:8001`，接口文档：`http://localhost:8001/docs`。
首次启动会自动建表并写入演示数据（管理员/学生/实验室/设备/预约）。

### 2. 前端

```bash
cd frontend
npm install
npm run dev
```

前端地址：`http://localhost:5173`。Vite 已配置 `/api` 和 `/static` 代理到后端。

### 3. 演示账号

| 角色 | 用户名 | 密码 |
| --- | --- | --- |
| 管理员 | `admin` | `admin123` |
| 学生 | `student` | `123456` |

## 接入大模型

复制 `backend/.env.example` 为 `backend/.env`，填写：

```env
LLM_API_KEY=你的密钥
LLM_BASE_URL=https://api.deepseek.com
LLM_MODEL=deepseek-chat
# 可选：使用 OpenAI 兼容的 embedding 模型；留空则使用内置本地哈希向量
LLM_EMBEDDING_MODEL=
```

- 不填密钥也能完整运行：AI 链路自动降级为本地启发式模型 + 本地哈希向量，RAG / Tool Calling / LangGraph / SSE 的流程和前端效果均可演示。
- 填了密钥后，工具调用由模型自主决策，回答为真实大模型流式输出。
- 换 MySQL：`pip install pymysql`，并把 `DATABASE_URL` 改为 `mysql+pymysql://root:密码@localhost:3306/lab_agent?charset=utf8mb4`，同时可执行 `backend/sql/lab_agent.sql`。

## 核心功能

**业务系统**
- JWT 登录注册、当前用户、个人资料、修改密码、头像上传
- 用户管理（管理员 CRUD、启停）、实验室管理、设备管理
- 学生端实验室/设备列表、提交预约、我的预约、取消预约
- 管理员预约审核（通过/驳回，含时段冲突二次校验）
- 统一响应格式 `{code, msg, data}` + 全局异常处理

**AI 助手**
- RAG：`app/ai/knowledge/*.md` 中的规则文档切片向量化，检索后注入回答
- Tool Calling：实验室/设备查询、时段检查、我的预约、知识检索、提交预约
- LangGraph：`意图识别 → RAG 检索 → 工具调用 → 预约节点 → 组织回答`，多轮澄清与确认提交
- SSE：`step` 事件推送每个执行节点，`token` 事件流式输出答案，`done` 返回结构化结果
- 预约校验规则与业务 API 共用 `utils/booking_service.py`，AI 与手工提交行为一致

## 主要接口

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/api/auth/register` | 注册 |
| POST | `/api/auth/login` | 登录，返回 token |
| GET | `/api/auth/me` | 当前用户 |
| GET/POST/PUT/DELETE | `/api/users` | 用户管理（管理员） |
| GET | `/api/labs` | 实验室列表 |
| GET/POST/PUT/DELETE | `/api/equipments` | 设备管理（写操作需管理员） |
| POST | `/api/bookings` | 提交预约 |
| GET | `/api/bookings/mine` | 我的预约 |
| POST | `/api/bookings/{id}/review` | 审核预约（管理员） |
| POST | `/api/bookings/{id}/cancel` | 取消预约 |
| POST | `/api/chat` | AI 对话（`stream: true` 时返回 SSE） |
| GET | `/api/chat/knowledge` | 知识库状态 |

## AI 助手示例对话

- 「实验室有哪些开放时间？」（RAG + 实验室列表工具）
- 「预约规则是什么？」（RAG）
- 「列出所有设备」（Tool Calling 查询实时数据）
- 「帮我预约人工智能实验室明天 14:00 到 16:00」（Agent 查空闲 → 要求确认 → 回复「确认预约」后提交）
