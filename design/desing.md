# 基于 LLM Agent 的游戏数值仿真与生命周期分析平台设计文档

## 1. 项目目标

构建一个利用大语言模型（LLM）驱动的虚拟玩家生态系统（Virtual Player Ecosystem），用于模拟真实玩家在游戏中的行为、付费、成长、流失、社交传播以及内容消耗过程，从而辅助游戏策划验证：

* 数值设计是否合理
* 资源循环是否健康
* 玩家成长节奏是否符合预期
* 玩法生命周期是否足够长
* 活动投放是否有效
* 商业化策略是否合理
* 游戏经济是否会通货膨胀
* 长期留存是否存在风险

本系统本质上是一个：

> AI Agent 驱动的游戏世界数字孪生（Digital Twin）

---

# 2. 总体架构

```text
                    ┌────────────────────┐
                    │ 数值配置中心        │
                    │ YAML / Excel       │
                    └─────────┬──────────┘
                              │
                              ▼

┌────────────────────────────────────────────┐
│             Simulation Engine              │
│--------------------------------------------│
│ Economy Engine                             │
│ Battle Engine                              │
│ Growth Engine                              │
│ Retention Engine                           │
│ Monetization Engine                        │
└────────────────────────────────────────────┘
                              │
                              ▼

┌────────────────────────────────────────────┐
│              Agent Layer                   │
│--------------------------------------------│
│ Whale Agent                                │
│ F2P Agent                                  │
│ Casual Agent                               │
│ Hardcore Agent                             │
│ Collector Agent                            │
│ Guild Leader Agent                         │
│ Streamer Agent                             │
└────────────────────────────────────────────┘
                              │
                              ▼

┌────────────────────────────────────────────┐
│          Social Simulation Layer           │
│--------------------------------------------│
│ Community                                  │
│ Guild                                      │
│ Forum                                      │
│ Streamer Influence                         │
│ Social Sentiment                           │
└────────────────────────────────────────────┘
                              │
                              ▼

┌────────────────────────────────────────────┐
│              Analysis Layer                │
│--------------------------------------------│
│ Economy Analyzer                           │
│ Lifecycle Analyzer                         │
│ Revenue Analyzer                           │
│ Retention Analyzer                         │
│ Balance Analyzer                           │
└────────────────────────────────────────────┘
                              │
                              ▼

                    自动生成分析报告
```

---

# 3. 核心设计思想

传统模拟：

```text
资源 -> 消耗 -> 结果
```

LLM Agent 模拟：

```text
资源
 ↓
玩家认知
 ↓
玩家决策
 ↓
玩家行为
 ↓
经济变化
 ↓
社区反馈
 ↓
行为再变化
```

模拟的不再只是资源流动。

而是：

> 玩家心理与社会行为。

---

# 4. Agent 体系设计

## Agent 基类

```python
class PlayerAgent:
    id
    profile
    memory
    emotion
    inventory
    progress
    social_graph

    decide()

    reflect()

    act()
```

---

# 5. 玩家画像体系

## F2P

特点：

* 不付费
* 资源敏感
* 长期规划

配置：

```yaml
type: f2p

monthly_budget: 0

resource_sensitivity: 0.9

quit_threshold: 0.5

save_tendency: 0.8

gacha_desire: 0.4
```

---

## 小R

```yaml
type: low_spender

monthly_budget: 30

competitiveness: 0.6

event_participation: 0.8
```

---

## 中R

```yaml
monthly_budget: 200

meta_focus: 0.7

efficiency_focus: 0.8
```

---

## 鲸鱼

```yaml
monthly_budget: 5000

power_priority: 1.0

collection_priority: 1.0
```

---

## 强度党

```yaml
meta_following: 1.0

collection_interest: 0.1
```

---

## 收集党

```yaml
collection_interest: 1.0

meta_following: 0.2
```

---

## 社交党

```yaml
guild_dependency: 0.9

community_activity: 1.0
```

---

# 6. Agent 心理模型

Agent 不只看资源。

还需要心理状态。

```yaml
emotion:

  satisfaction:
    value: 0.7

  frustration:
    value: 0.2

  motivation:
    value: 0.8

  excitement:
    value: 0.5
```

---

## 情绪影响决策

例如：

```text
连续卡关
→ frustration ↑

frustration > 0.8
→ 弃坑概率提升

excitement > 0.8
→ 抽卡概率提升
```

---

# 7. Agent 长期记忆系统

采用 Memory Layer。

结构：

```yaml
memory:

  important_events:

    - first_ssr
    - anniversary
    - bad_gacha

  social_events:

    - guild_conflict
    - streamer_recommendation

  spending_history:
    ...
```

---

作用：

影响未来行为。

例如：

```text
连续三次抽卡爆死

→ 降低付费欲望
```

---

# 8. LLM 决策引擎

核心 Prompt：

```text
你是一名重度强度党玩家。

当前状态：

等级：45
钻石：12000

当前卡池：
限定角色 A

社区评价：
T0

你下月预算：
100元

请决定：

1 是否抽卡
2 抽多少
3 原因
```

返回：

```json
{
  "action":"gacha",
  "budget":80,
  "reason":"角色过强"
}
```

---

# 9. Agent Reflection（反思机制）

每天结束：

```text
今日体验如何？

是否获得成长？

是否值得继续玩？

是否推荐朋友？
```

生成：

```yaml
daily_reflection:

  satisfaction: 0.75

  retention_intent: 0.82

  spending_intent: 0.3
```

---

# 10. 社交传播系统

Agent 之间形成网络。

```text
鲸鱼
 ↓
主播
 ↓
社区
 ↓
普通玩家
```

---

## 社交图

```python
networkx.Graph()
```

节点：

* 玩家
* 公会
* 主播

边：

* 关注
* 好友
* 公会关系

---

# 11. 社区舆情系统

每个 Agent 发表观点：

```text
角色太弱
活动奖励少
周年庆良心
```

LLM 分类：

```yaml
sentiment:

  positive: 0.7

  neutral: 0.2

  negative: 0.1
```

聚合形成：

```yaml
community_sentiment:
  0.62
```

---

# 12. 游戏经济系统

## Source

资源来源：

```yaml
daily
quest
dungeon
event
mail
battle_pass
```

---

## Sink

资源消耗：

```yaml
upgrade
enhance
gacha
shop
craft
```

---

每日统计：

```text
净产出

source - sink
```

---

# 13. 战斗模拟器

输入：

```yaml
player_power
enemy_power
strategy
```

输出：

```yaml
win_rate
battle_time
resource_gain
```

---

# 14. 成长模拟器

模拟：

```text
等级成长
装备成长
角色成长
技能成长
```

生成：

```text
战力曲线
```

---

# 15. 抽卡模拟器

支持：

* 保底
* 歪池
* UP池

输出：

```yaml
avg_cost

median_cost

p95_cost
```

---

# 16. 生命周期模拟

## 内容生命周期

例如：

```text
主线
塔
竞技场
公会战
```

统计：

```yaml
completion_days

burnout_days
```

---

## 玩家生命周期

阶段：

```text
新手期

成长期

稳定期

倦怠期

流失期
```

---

# 17. 留存预测系统

模拟：

```text
D1
D3
D7
D14
D30
```

因素：

* 成长速度
* 社交关系
* 活动频率
* 卡关情况

---

# 18. 收入模拟系统

输出：

```yaml
ARPU

ARPPU

LTV

pay_rate
```

---

同时模拟：

```text
活动收入

卡池收入

通行证收入
```

---

# 19. 多版本实验系统

支持：

```text
Version A
Version B
Version C
```

自动运行：

```text
10000 F2P

5000 小R

1000 中R

300 鲸鱼
```

---

比较：

```text
收入

留存

生命周期

经济健康度
```

---

# 20. 自动分析 Agent

## Economy Analyst

负责：

* 通胀
* 资源缺口
* Sink不足

---

## Lifecycle Analyst

负责：

* 内容消耗速度
* 毕业周期

---

## Retention Analyst

负责：

* 留存下降原因

---

## Monetization Analyst

负责：

* 收入问题

---

# 21. Claude Code 项目目录

```text
game-ai-lab/

├── configs/
│
├── simulator/
│   ├── economy/
│   ├── battle/
│   ├── growth/
│   ├── lifecycle/
│
├── agents/
│   ├── player/
│   ├── whale/
│   ├── f2p/
│   ├── streamer/
│   ├── guild_leader/
│
├── memory/
│
├── social/
│
├── experiments/
│
├── reports/
│
├── analysis/
│
├── dashboard/
│
└── .claude/
    ├── skills/
    ├── references/
    ├── commands/
    └── agents/
```

---

# 22. Claude Skills 设计

建议构建以下 Skill：

```text
review-economy

review-retention

review-lifecycle

review-gacha

review-revenue

simulate-event

simulate-anniversary

detect-inflation

compare-versions

optimize-balance
```

---

# 23. 推荐技术栈

### 模拟层

* Python
* NumPy
* Pandas
* SimPy

### Agent 编排

* LangGraph
* PydanticAI
* Claude Code

### 数据

* SQLite（MVP）
* DuckDB（分析）
* PostgreSQL（生产）

### 记忆

* 向量数据库（可选）
* JSON Memory（MVP）

### 可视化

* FastAPI
* React
* ECharts

---

# 24. MVP 开发顺序

## 第1阶段

规则模拟器

* 资源
* 成长
* 战斗

## 第2阶段

人格系统

* 玩家画像
* 决策规则

## 第3阶段

LLM Agent

* 决策
* 反思
* 记忆

## 第4阶段

社区系统

* 舆情
* 社交传播

## 第5阶段

自动分析与调优

* 生命周期预测
* 自动平衡建议
* 参数优化实验

---

这个架构的核心原则是：

**LLM 不负责高频数值计算，而负责决策、认知、情绪、社交和反思；数值模拟引擎负责大规模计算。**

这样才能同时兼顾：

* 真实性（Agent 行为接近真实玩家）
* 可解释性（能看到为什么做出决策）
* 成本可控（不需要为每个玩家调用 LLM）
* 可扩展性（支持数万到数十万虚拟玩家规模）
