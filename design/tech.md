# AI Game Economy Lab

## 客户端与服务端完整技术设计文档（V1.0）

---

# 一、项目定位

## 项目名称

AI Game Economy Lab

（AI 游戏经济与生命周期仿真平台）

---

## 项目目标

利用：

* 多LLM Agent
* 游戏经济模拟器
* 玩家行为模拟
* 社区传播模拟
* 生命周期分析

构建一套可用于：

* 游戏立项验证
* 数值验证
* 商业化验证
* 活动验证
* 玩法生命周期验证

的平台。

---

# 二、总体架构

## 系统逻辑架构

```text
┌───────────────────────────────────────┐
│               Web Client              │
│      React / NextJS Dashboard         │
└───────────────────────────────────────┘
                    │
                    ▼

┌───────────────────────────────────────┐
│                API Gateway            │
│                FastAPI                │
└───────────────────────────────────────┘
                    │
──────────────────────────────────────────

        Experiment Service

        Simulation Service

        Agent Service

        Analysis Service

        Report Service

        Config Service

        LLM Gateway

──────────────────────────────────────────
                    │

┌───────────────────────────────────────┐
│              Data Layer               │
│ PostgreSQL                            │
│ DuckDB                                │
│ Redis                                 │
│ Qdrant(Optional)                      │
└───────────────────────────────────────┘
```

---

# 三、前端技术设计

---

# 技术栈

| 模块        | 技术              |
| --------- | --------------- |
| Framework | Next.js 15      |
| Language  | TypeScript      |
| UI        | Ant Design      |
| State     | Zustand         |
| Request   | TanStack Query  |
| Chart     | ECharts         |
| Form      | React Hook Form |
| Routing   | App Router      |
| Auth      | NextAuth        |
| Editor    | Monaco          |
| Layout    | TailwindCSS     |

---

# 前端目录设计

```text
frontend/

src/

├── app/

├── components/

├── pages/

├── services/

├── hooks/

├── stores/

├── schemas/

├── utils/

├── layouts/

├── constants/

├── styles/

└── types/
```

---

# 页面规划

---

## Dashboard

```text
/dashboard
```

展示：

* 实验总览
* 运行状态
* 成本统计
* Agent数量
* 最近实验

---

## Experiment

```text
/experiments
```

功能：

* 创建实验
* 编辑配置
* 启动实验
* 查看结果

---

## Simulation

```text
/simulation
```

展示：

* 资源变化曲线
* 收入变化曲线
* 生命周期曲线

---

## Agent Center

```text
/agents
```

管理：

* Agent模板
* 人格配置
* Prompt模板

---

## Economy

```text
/economy
```

展示：

* Source
* Sink
* Inflation

---

## Revenue

```text
/revenue
```

展示：

* ARPU
* ARPPU
* LTV

---

## Community

```text
/community
```

展示：

* 社区情绪
* 热点话题
* 玩家反馈

---

## Reports

```text
/reports
```

展示：

* 自动分析报告

---

## LLM Management

```text
/models
```

管理：

* OpenAI
* Claude
* Kimi
* DeepSeek
* MiniMax
* GLM

---

# 状态管理

采用：

```text
Zustand
```

Store划分：

```text
stores/

experiment.store.ts

simulation.store.ts

agent.store.ts

llm.store.ts

report.store.ts
```

---

# API调用

统一封装：

```typescript
/api/experiments

/api/simulation

/api/agents

/api/reports

/api/models
```

---

# 图表组件

统一基于：

ECharts

封装：

```text
LineChart

BarChart

PieChart

HeatmapChart

TimelineChart

RadarChart

NetworkGraph
```

---

# Monaco配置编辑器

用于：

YAML编辑

支持：

```yaml
economy:

 gold:
  daily:1000
```

实时校验。

---

# 四、服务端设计

---

# 技术栈

| 模块            | 技术          |
| ------------- | ----------- |
| Language      | Python 3.12 |
| Framework     | FastAPI     |
| Validation    | Pydantic v2 |
| ORM           | SQLAlchemy  |
| Migration     | Alembic     |
| Task Queue    | Celery      |
| Scheduler     | APScheduler |
| Cache         | Redis       |
| Analysis      | Pandas      |
| Simulation    | NumPy       |
| Event Engine  | SimPy       |
| Agent Graph   | LangGraph   |
| LLM Framework | PydanticAI  |

---

# 后端目录设计

```text
backend/

app/

├── api/

├── core/

├── modules/

├── services/

├── repositories/

├── models/

├── schemas/

├── simulator/

├── agents/

├── llm/

├── analysis/

├── reports/

├── tasks/

├── workers/

├── configs/

└── scripts/
```

---

# 五、模块设计

---

# Config Service

负责：

配置管理

支持：

```yaml
经济系统

抽卡系统

角色系统

副本系统

活动系统
```

---

API：

```text
GET /configs

POST /configs

PUT /configs

DELETE /configs
```

---

# Experiment Service

负责：

实验管理

实体：

```python
Experiment
```

包含：

```python
id

name

version

status

created_at
```

---

API：

```text
POST /experiments

GET /experiments

GET /experiments/{id}

DELETE /experiments/{id}
```

---

# Simulation Service

核心服务。

负责：

启动模拟。

---

接口：

```python
run_simulation()

stop_simulation()

replay()
```

---

# 六、Simulation Engine

---

# Economy Engine

负责：

资源流转。

模型：

```python
Source

Sink

Currency

```

---

输出：

```python
gold_income

gold_cost

inflation_rate
```

---

# Battle Engine

负责：

战斗模拟。

输入：

```python
PlayerPower

EnemyPower
```

输出：

```python
WinRate

BattleTime
```

---

# Growth Engine

负责：

成长曲线。

计算：

```python
等级

战力

装备

技能
```

---

# Revenue Engine

负责：

收入模拟。

输出：

```python
ARPU

ARPPU

LTV
```

---

# Lifecycle Engine

负责：

生命周期。

统计：

```python
玩法完成时间

角色毕业时间

活动消耗时间
```

---

# 七、Agent系统设计

---

# Agent目录

```text
agents/

player/

guild/

streamer/

community/
```

---

# Agent结构

```python
class BaseAgent:

    profile

    memory

    emotion

    inventory

    planner

    reflection
```

---

# Player Agent

负责：

玩家决策。

行为：

```python
登录

抽卡

强化

消费

社交

退游
```

---

# Whale Agent

特点：

```yaml
monthly_budget:5000

power_priority:1
```

---

# F2P Agent

特点：

```yaml
monthly_budget:0

resource_sensitive:1
```

---

# 八、Memory系统

---

# 短期记忆

Redis

保存：

```python
最近行为
```

---

# 长期记忆

Qdrant

保存：

```python
历史活动

历史抽卡

社区事件
```

---

# 九、LLM Gateway设计

---

# Provider抽象

```python
BaseProvider
```

统一接口：

```python
chat()

embedding()

tool_call()
```

---

# Provider实现

```text
providers/

openai/

claude/

kimi/

deepseek/

minimax/

glm/
```

---

# 路由器

```python
ModelRouter
```

根据任务自动选择模型。

---

配置：

```yaml
player_agent:
  deepseek

economy_analysis:
  openai

design_review:
  claude

community_analysis:
  kimi

social_agent:
  minimax
```

---

# 十、分析系统

---

# Economy Analyst

分析：

* 通胀
* Sink不足

---

# Lifecycle Analyst

分析：

* 毕业速度
* 内容消耗

---

# Retention Analyst

分析：

* 流失原因

---

# Monetization Analyst

分析：

* 收费压力

---

# 十一、报告系统

---

支持：

HTML

Markdown

PDF

---

自动生成：

```text
经济报告

收入报告

留存报告

生命周期报告

活动分析报告
```

---

# 十二、数据库设计

---

# PostgreSQL

核心业务库。

表：

```sql
users

experiments

simulation_runs

agents

reports

configs
```

---

# DuckDB

分析库。

保存：

```text
千万级模拟结果
```

---

# Redis

缓存：

```text
session

queue

memory
```

---

# Qdrant

Agent长期记忆。

---

# 十三、任务系统

Celery

---

任务：

```python
run_simulation

analyze_result

generate_report

agent_reflection
```

---

# 十四、部署架构

开发环境：

```yaml
Docker Compose
```

包含：

```text
frontend

backend

postgres

redis

duckdb

qdrant
```

---

生产环境：

Kubernetes

服务：

```text
frontend

api

simulation-worker

agent-worker

report-worker

llm-gateway

postgres

redis

qdrant
```

---

# 十五、推荐MVP实现顺序

## Sprint1

实现：

* 配置中心
* Economy Engine
* Growth Engine

---

## Sprint2

实现：

* Player Agent
* DeepSeek接入
* 实验系统

---

## Sprint3

实现：

* 自动分析
* 自动报告

---

## Sprint4

实现：

* Dashboard
* 多模型支持

---

## Sprint5

实现：

* 社区模拟
* 生命周期预测

---

# 最终交付能力

平台能够支持：

* 数十万虚拟玩家模拟
* 多版本数值对比
* 生命周期预测
* 自动平衡性分析
* 自动活动评估
* 多 LLM Agent 行为模拟
* 社区传播与舆情推演
* 自动生成策划复盘报告

形成一个完整的 **AI 驱动游戏数值设计与运营决策平台**。
