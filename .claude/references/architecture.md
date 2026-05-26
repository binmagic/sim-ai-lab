# 架构参考

## 系统逻辑架构

```text
┌───────────────────────────────────────┐
│           Web Client                  │
│     Next.js 15 / React Dashboard      │
│  /dashboard /experiments /simulation  │
│  /agents /economy /revenue /community │
└───────────────────────┬───────────────┘
                        │ HTTP / TanStack Query
                        ▼
┌───────────────────────────────────────┐
│            API Gateway                │
│            FastAPI                    │
│  /api/experiments /api/simulation     │
│  /api/agents /api/reports             │
│  /api/configs /api/models             │
└───────────────────────┬───────────────┘
                        │
        ┌───────────────┼───────────────┐
        ▼               ▼               ▼
  Experiment       Simulation       Agent
  Service          Service          Service
        │               │               │
        └───────────────┼───────────────┘
                        │ Celery Tasks
                        ▼
┌───────────────────────────────────────┐
│         Simulation Engine             │
│  Economy / Battle / Growth /          │
│  Gacha / Revenue / Lifecycle          │
└───────────────────────┬───────────────┘
                        │ Events
                        ▼
┌───────────────────────────────────────┐
│           Agent Layer                 │
│  F2P / Whale / Player / Guild /       │
│  Streamer / Community                 │
│  + LLM Gateway (10% decisions)        │
└───────────────────────┬───────────────┘
                        │
                        ▼
┌───────────────────────────────────────┐
│        Analysis Layer                 │
│  Economy / Revenue / Retention /      │
│  Lifecycle Analyzer                   │
└───────────────────────┬───────────────┘
                        │
                        ▼
┌───────────────────────────────────────┐
│           Data Layer                  │
│  PostgreSQL  DuckDB  Redis  Qdrant    │
└───────────────────────────────────────┘
```

## 数据流

```text
资源 → 玩家认知 → 玩家决策 → 玩家行为 → 经济变化 → 社区反馈 → 行为再变化
```

传统模拟只跑 `资源 → 消耗 → 结果`；本平台模拟的是**玩家心理与社会行为**。

## 依赖方向

- **下层不依赖上层**：Simulator 不知道 Agent 存在，Agent 不知道 Analysis 存在
- **跨层通信通过 Event Bus**：`simulator/events.py` 定义全部事件类型
- **持久化层中立**：PostgreSQL/DuckDB 由 orchestrator 写，所有层只产出对象
- **前端不直接调 LLM**：必须经过 backend LLM Gateway

## 数据库职责划分

| 数据库 | 存储内容 | 访问方式 |
|--------|----------|----------|
| PostgreSQL | users / experiments / simulation_runs / agents / reports / configs | SQLAlchemy ORM |
| DuckDB | 千万级模拟结果（每日 step 数据） | 直接 SQL 查询 |
| Redis | session / task queue / Agent 短期记忆 | redis-py |
| Qdrant | Agent 长期记忆向量 | qdrant-client |

## MVP 实施顺序（Sprint）

| Sprint | 模块 | 验收标准 |
|--------|------|----------|
| 1 | 配置中心 + Economy Engine + Growth Engine | 同 seed 可复现，10k agents 30 天 < 30s |
| 2 | Player Agent + DeepSeek 接入 + 实验系统 | 端到端实验跑通，LLM 有 fallback |
| 3 | 自动分析 + 自动报告 | Markdown/HTML/PDF 报告自动生成 |
| 4 | Dashboard + 多模型支持 | Web UI 可查看实验结果和图表 |
| 5 | 社区模拟 + 生命周期预测 | 舆情聚合 < 1s，可追溯到具体 Agent |

## 模块清单

### Simulation Engine（`backend/app/simulator/`）

- `economy/engine.py` — source/sink 模型、通胀检测，输出 `EconomyResult`
- `battle/engine.py` — 输入 `(player_power, enemy_power)` 输出 `(win_rate, time, gain)`
- `growth/engine.py` — 等级/装备/技能/角色成长曲线，输出 `GrowthResult`
- `gacha/simulator.py` — 保底、歪池、UP 池，输出 `avg_cost/median_cost/p95_cost`
- `revenue/engine.py` — ARPU/ARPPU/LTV 模拟，输出 `RevenueResult`
- `lifecycle/engine.py` — 玩家阶段判定：新手→成长→稳定→倦怠→流失

### Agent Layer（`backend/app/agents/`）

- `base.py` — `BaseAgent` 抽象基类（decide/reflect/act）
- `f2p/agent.py` — F2P 玩家（不付费，资源敏感）
- `whale/agent.py` — 鲸鱼玩家（高消费，收集+强度）
- `player/` — 通用玩家逻辑
- `guild/` — 公会行为
- `streamer/` — 主播影响力传播
- `community/` — 社区舆情发言

### LLM Gateway（`backend/app/llm/`）

- `base.py` — `BaseProvider` 抽象（chat/embedding/tool_call）
- `providers/<name>/provider.py` — 各 LLM 实现
- `router/model_router.py` — 任务→模型路由表

### Analysis Layer（`backend/app/analysis/`）

- `economy.py` — 通胀、资源缺口、sink 不足
- `lifecycle.py` — 内容消耗速度、毕业周期
- `retention.py` — D1/D7/D14/D30 留存
- `revenue.py` — ARPU / ARPPU / LTV / pay_rate

### Celery Tasks（`backend/app/tasks/`）

- `simulation.py` — `run_simulation` / `stop_simulation` / `replay_simulation`
- `analysis.py` — `analyze_result`
- `report.py` — `generate_report`（markdown/html/pdf）
- `agent.py` — `agent_reflection`

### Frontend Pages（`frontend/src/app/`）

| 路由 | 功能 |
|------|------|
| `/dashboard` | 实验总览、运行状态、成本统计 |
| `/experiments` | 创建/编辑/启动实验 |
| `/simulation` | 资源/收入/生命周期曲线 |
| `/agents` | Agent 模板、人格配置、Prompt 模板 |
| `/economy` | Source/Sink/Inflation 分析 |
| `/revenue` | ARPU/ARPPU/LTV |
| `/community` | 社区情绪、热点话题 |
| `/reports` | 自动分析报告 |
| `/models` | LLM 多模型管理 |

## 留存预测维度

D1 / D3 / D7 / D14 / D30，影响因素：成长速度、社交关系、活动频率、卡关情况。

## 多版本实验

`experiments/<scenario>_v<n>.yaml` 定义版本 A/B/C，默认人群构成：

```yaml
population:
  f2p: 10000
  low_spender: 5000
  mid_spender: 1000
  whale: 300
```

对比指标：收入、留存、生命周期、经济健康度。

## 部署架构

- **开发**：`deploy/docker/docker-compose.yml`（frontend + backend + postgres + redis + qdrant）
- **生产**：`deploy/k8s/`（frontend / api / simulation-worker / agent-worker / report-worker / llm-gateway）
