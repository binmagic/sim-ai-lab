# 技术栈参考

## Backend 核心栈（Sprint 1-3 必备）

| 模块 | 技术 | 版本 | 用途 |
|------|------|------|------|
| 语言 | Python | 3.12+ | 全部业务代码 |
| Web 框架 | FastAPI | ≥0.110 | API Gateway |
| 数据校验 | Pydantic v2 | ≥2.6 | Config/State/Schema |
| ORM | SQLAlchemy | ≥2.0 | 异步数据库访问 |
| 迁移 | Alembic | ≥1.13 | 数据库版本管理 |
| 任务队列 | Celery | ≥5.3 | 长实验后台执行 |
| 调度 | APScheduler | ≥3.10 | 定时任务 |
| 数值计算 | NumPy | ≥1.26 | 向量化模拟 |
| 数据处理 | Pandas | ≥2.1 | 统计、分组、报表 |
| 事件系统 | SimPy | ≥4.1 | 离散事件、tick 调度 |
| Agent 编排 | LangGraph | ≥0.2 | 多 Agent 流程图 |
| LLM 框架 | PydanticAI | ≥0.0.13 | 结构化 LLM 输出 |
| 配置 | PyYAML | ≥6.0 | YAML 配置加载 |
| 社交图 | NetworkX | ≥3.2 | 玩家关系图 |
| 主数据库 | PostgreSQL | 16 | 核心业务数据 |
| 分析数据库 | DuckDB | ≥0.10 | 千万级模拟结果查询 |
| 缓存/队列 | Redis | 7 | session/queue/短期记忆 |
| 向量数据库 | Qdrant | ≥1.9 | Agent 长期记忆语义检索 |
| 测试 | pytest + pytest-benchmark | ≥8.0 | 单元/性能 |

## Frontend 核心栈（Sprint 4）

| 模块 | 技术 | 版本 | 用途 |
|------|------|------|------|
| 框架 | Next.js | 15 | App Router SSR |
| 语言 | TypeScript | ≥5.4 | 类型安全 |
| UI | Ant Design | ≥5.17 | 组件库 |
| 状态 | Zustand | ≥4.5 | 轻量全局状态 |
| 请求 | TanStack Query | ≥5.40 | 服务端状态缓存 |
| 图表 | ECharts | ≥5.5 | 收入/留存/生命周期曲线 |
| 表单 | React Hook Form | ≥7.51 | 实验配置表单 |
| 编辑器 | Monaco | ≥4.6 | YAML 配置在线编辑 |
| 样式 | TailwindCSS | ≥3.4 | 布局 |
| 认证 | NextAuth | ≥4.24 | 用户登录 |

## LLM 任务路由

| 任务类型 | 默认模型 | 原因 |
|----------|----------|------|
| `player_agent` | DeepSeek | 高频决策，成本低 |
| `economy_analysis` | OpenAI | 数值分析能力强 |
| `design_review` | Claude | 长文推理，设计评审 |
| `community_analysis` | Kimi | 中文社区内容理解 |
| `social_agent` | Minimax | 社交对话生成 |

路由实现：`backend/app/llm/router/model_router.py`

## 选型理由

### 为什么 Python 全栈后端

核心逻辑全部依赖 Python 生态：NumPy / Pandas / SimPy / LangGraph / Claude SDK。再引入 Java/Node 只增加心智成本。

### 为什么 FastAPI

异步原生、Pydantic 集成、OpenAPI 自动生成。对图表数据 API 完全够用。

### 为什么 DuckDB

数值分析场景下列式存储远快于 PostgreSQL。千万级模拟结果聚合在 DuckDB 上是秒级。

### 为什么 LangGraph

Agent 流程图天然适合状态机表达：`decide → act → reflect → memory_update`。比手写 if/else 链可读、可调试。

### 为什么 Qdrant

Agent 长期记忆需要语义检索（"上次抽卡爆死是什么时候"），向量数据库比 JSON 文件更适合。

## 性能预期

| 场景 | 目标 |
|------|------|
| 10k agents × 30 天纯模拟 | < 30s |
| 10k agents × 365 天纯模拟 | < 5min |
| 单次 LLM 决策（含网络） | < 3s |
| 1k agents × 30 天含 LLM | < 10min（带缓存） |
| 实验报告生成 | < 30s |
| DuckDB 千万行聚合查询 | < 5s |

## 禁用清单

- 全局可变状态（`globals()` 写、`os.environ` 写）
- 同步阻塞 LLM 调用在 tick 循环里
- `random.random()`、`numpy.random.rand()` 等全局 RNG
- 数值硬编码（公式常数必须从 YAML 加载）
- 顶层 I/O（import 时读文件、连数据库）
- TypeScript `any`（用 `unknown` + 类型守卫代替）
- 前端直接调用 LLM API（必须经过 backend LLM Gateway）

## pyproject.toml 关键依赖

```toml
[project]
requires-python = ">=3.12"
dependencies = [
  "fastapi>=0.110.0", "uvicorn[standard]>=0.27.0",
  "pydantic>=2.6.0", "pydantic-settings>=2.2.0",
  "sqlalchemy[asyncio]>=2.0.0", "alembic>=1.13.0", "asyncpg>=0.29.0",
  "numpy>=1.26.0", "pandas>=2.1.0", "simpy>=4.1.0",
  "langgraph>=0.2.0", "pydantic-ai>=0.0.13",
  "anthropic>=0.34.0", "openai>=1.30.0",
  "celery[redis]>=5.3.0", "redis>=5.0.0",
  "duckdb>=0.10.0", "qdrant-client>=1.9.0",
  "networkx>=3.2.0", "pyyaml>=6.0.0", "jinja2>=3.1.0",
]
```
