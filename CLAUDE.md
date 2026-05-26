# sim-ai-lab — AI Game Economy Lab

基于多 LLM Agent 的游戏经济与生命周期仿真平台。利用大语言模型驱动的虚拟玩家生态系统模拟真实玩家行为，辅助游戏策划验证数值设计、资源循环、玩家成长节奏、商业化策略与长期留存。

> AI Agent 驱动的游戏世界数字孪生（Digital Twin）

## Technology Stack

### Backend（Python 3.12）

| 模块 | 技术 |
|------|------|
| Framework | FastAPI |
| Validation | Pydantic v2 |
| ORM | SQLAlchemy + Alembic |
| Task Queue | Celery + Redis |
| Simulation | NumPy + Pandas + SimPy |
| Agent Graph | LangGraph + PydanticAI |
| LLM | Claude / OpenAI / DeepSeek / Kimi / Minimax / GLM |
| Database | PostgreSQL + DuckDB + Redis + Qdrant |

### Frontend（Next.js 15）

| 模块 | 技术 |
|------|------|
| Framework | Next.js 15 + TypeScript |
| UI | Ant Design |
| State | Zustand |
| Request | TanStack Query |
| Chart | ECharts |
| Form | React Hook Form |
| Editor | Monaco（YAML 配置编辑） |

详见 @.claude/references/tech-stack.md

## Project Structure

```text
sim-ai-lab/
├── frontend/                     # Next.js 15 Dashboard
│   └── src/
│       ├── app/                  # App Router 页面
│       ├── components/           # 通用组件
│       ├── services/             # API 调用层（axios）
│       ├── stores/               # Zustand stores
│       ├── hooks/                # 自定义 hooks
│       ├── schemas/              # Zod schema
│       └── types/                # TypeScript 类型
├── backend/
│   └── app/
│       ├── api/                  # FastAPI 路由
│       ├── core/                 # 配置、数据库连接
│       ├── simulator/            # 数值模拟引擎（无 LLM）
│       │   ├── economy/          # source/sink 经济模型
│       │   ├── battle/           # 战斗模拟器
│       │   ├── growth/           # 成长曲线
│       │   ├── gacha/            # 抽卡模拟器
│       │   ├── revenue/          # 收入模拟
│       │   └── lifecycle/        # 玩家生命周期
│       ├── agents/               # LLM Agent 体系
│       │   ├── base.py           # BaseAgent 基类
│       │   ├── f2p/              # F2P Agent
│       │   ├── whale/            # 鲸鱼 Agent
│       │   ├── player/           # 通用玩家
│       │   ├── guild/            # 公会
│       │   ├── streamer/         # 主播
│       │   └── community/        # 社区
│       ├── llm/                  # LLM Gateway
│       │   ├── base.py           # BaseProvider 抽象
│       │   ├── providers/        # openai/claude/kimi/deepseek/minimax/glm
│       │   └── router/           # ModelRouter（任务→模型路由）
│       ├── analysis/             # 自动分析（economy/revenue/retention/lifecycle）
│       ├── tasks/                # Celery 任务
│       ├── memory/               # Agent 记忆（short_term/long_term）
│       ├── models/               # SQLAlchemy ORM 模型
│       ├── schemas/              # Pydantic 请求/响应 schema
│       ├── services/             # 业务逻辑层
│       ├── repositories/         # 数据访问层
│       └── reports/              # 报告生成
├── configs/                      # YAML 配置
│   ├── agents/                   # 玩家画像（f2p.yaml, whale.yaml …）
│   ├── economy/                  # 经济参数
│   ├── gacha/                    # 卡池配置
│   ├── populations/              # 人群构成
│   └── content/                  # 关卡/活动
├── experiments/                  # 实验定义 YAML
├── reports/                      # 自动生成报告（不入库）
├── deploy/
│   ├── docker/                   # docker-compose.yml
│   └── k8s/                      # Kubernetes manifests
└── tests/
    ├── unit/                     # 单元测试
    ├── integration/              # 集成测试
    ├── perf/                     # 性能基线
    └── llm/                      # LLM 录制响应测试
```

## Development Phases

| Sprint | 目标 | 产出 |
|--------|------|------|
| **Sprint 1** | 配置中心 + Economy Engine + Growth Engine | 可运行的经济/成长模拟 |
| **Sprint 2** | Player Agent + DeepSeek 接入 + 实验系统 | 端到端实验跑通 |
| **Sprint 3** | 自动分析 + 自动报告 | Markdown/HTML/PDF 报告 |
| **Sprint 4** | Dashboard + 多模型支持 | Web UI 可视化 |
| **Sprint 5** | 社区模拟 + 生命周期预测 | 完整 AI 玩家生态 |

## Commands

### 开发环境启动

```bash
# 一键启动所有服务（postgres/redis/qdrant/backend/frontend）
cd deploy/docker && docker compose up -d

# 仅启动后端（本地开发）
cd backend && uvicorn app.main:app --reload

# 仅启动前端
cd frontend && npm run dev

# 启动 Celery worker
cd backend && celery -A app.tasks.celery_app worker --loglevel=info
```

### 测试

```bash
cd backend && pytest tests/ -v
cd backend && pytest tests/perf/ --benchmark-only
```

### API 文档

后端启动后访问：`http://localhost:8000/docs`

## Architecture Principles

**核心原则**：LLM 不负责高频数值计算，只负责决策、认知、情绪、社交和反思；数值模拟引擎负责大规模计算。

### 90/10 法则

- **90% 规则引擎**：`upgrade()` / `battle()` / `farm()` / 资源结算 / 战力曲线 / 抽卡概率
- **10% LLM 决策**：`should_quit()` / `should_spend()` / `should_pull_banner()` / `reflect()` / 社区发言

禁止在每帧/每日 tick 同步调用 LLM。LLM 调用必须批量、异步、可缓存。

### LLM 任务路由

| 任务 | 模型 |
|------|------|
| player_agent | DeepSeek |
| economy_analysis | OpenAI |
| design_review | Claude |
| community_analysis | Kimi |
| social_agent | Minimax |

### 分层依赖

```text
Simulation Engine → Agent Layer → Social Layer → Analysis Layer
```

详见 @.claude/references/architecture.md

## Coding Standards

### Python 规范

- Python 3.12，强制类型注解（`from __future__ import annotations`）
- Pydantic v2 定义所有跨层数据结构（Config、AgentState、SimResult）
- 数值参数绝不硬编码，全部从 `configs/*.yaml` 加载
- 公开函数必须有 docstring（Google 风格）
- 随机性必须可复现：所有 RNG 来自显式注入的 `numpy.random.Generator`
- 模块入口用 `if __name__ == "__main__":` 包装，禁止顶层副作用

### TypeScript 规范

- 严格模式（`"strict": true`）
- 所有 API 响应类型必须有对应 TypeScript interface
- Zustand store 按业务域拆分（experiment / simulation / agent / llm / report）
- 禁止 `any`，用 `unknown` + 类型守卫代替

### 命名约定

| 类型 | 规范 | 示例 |
|------|------|------|
| Python 模块/文件 | `snake_case` | `economy_engine.py` |
| Python 类 | `PascalCase`，Agent 类以 `Agent` 结尾 | `WhaleAgent` |
| Python 常量 | `UPPER_SNAKE_CASE` | `MAX_PITY_COUNT` |
| TS 组件 | `PascalCase` | `EconomyChart.tsx` |
| TS store | `<domain>.store.ts` | `experiment.store.ts` |
| Agent 画像 YAML | `<archetype>.yaml` | `whale.yaml` |
| 实验配置 | `<scenario>_<version>.yaml` | `gacha_v2.yaml` |

详细规则按目录自动加载，见 `.claude/rules/`。

## Collaboration Protocol

- 多文件改动前先 propose 方案
- 数值/Agent 画像调整必须在 PR 描述里给出对比实验结果
- 不在主分支直接提交未跑过 `tests/` 的代码
- `reports/` 目录不入库，由 CI 重新生成
- API 变更必须同步更新 `backend/app/schemas/` 和前端 `src/services/`

## Context Management

- 长会话使用 `.claude/references/` 作为常驻知识
- 设计决策写入 `design/` 而非聊天上下文
- 超过 60% 上下文时主动 `/compact`
