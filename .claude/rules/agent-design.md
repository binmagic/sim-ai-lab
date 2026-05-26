---
paths:
  - "backend/app/agents/**"
  - "backend/app/memory/**"
---

# Agent 设计规则

## Agent 基类契约

所有 Agent 必须继承 `agents/base.py:PlayerAgent`，并实现：

- `decide(state, context) -> Action`：基于规则或 LLM 给出本回合行为
- `reflect(day_log) -> Reflection`：日终反思，更新情绪与记忆
- `act(action, world) -> Event`：执行行为，产生事件交给 Simulator

不允许 Agent 直接修改 Simulator 内部状态——只能返回 `Action`。

## 90/10 LLM 使用规则

| 必须用规则引擎 | 必须/可选用 LLM |
|----------------|-----------------|
| 资源结算 | `should_quit()` |
| 战力计算 | `should_spend()` |
| 升级/进化 | `should_pull_banner()` |
| 每日任务 | `community_post()` |
| 战斗胜负 | `daily_reflection()` |

**禁止**在每个 tick 同步调用 LLM。LLM 决策每天最多触发 1-3 次/agent，并按 `agent_id + day + decision_type` 缓存。

## Agent 数据结构

每个 Agent 实例必须包含以下字段（使用 Pydantic `BaseModel`）：

```python
class AgentState(BaseModel):
    id: str
    profile: AgentProfile        # 从 YAML 加载，不可变
    memory: AgentMemory          # 长期记忆，每天追加
    emotion: EmotionState        # satisfaction/frustration/motivation/excitement
    inventory: Inventory         # 资源持有
    progress: ProgressState      # 等级、关卡、毕业进度
    social_graph_id: str         # 引用，不内嵌图
```

不要把 social graph 嵌进 Agent，使用 `social/graph.py` 的全局 `NetworkX` 实例。

## 画像加载

- 画像 YAML 放在 `configs/agents/<archetype>.yaml`
- 加载入口统一通过 `agents/factory.py:create_agent(archetype, count, seed)`
- 同一画像的多个实例需在 `monthly_budget` 等数值字段上加正态扰动（系数从 `noise` 字段读取）
- 画像字段定义见 @.claude/references/agent-profiles.md

## 心理与情绪

情绪取值 `[0.0, 1.0]`，更新规则：

- 连续负面事件 → `frustration` ↑
- `frustration > 0.8` → quit 概率提升
- `excitement > 0.8` → gacha/spend 概率提升

情绪更新必须显式声明触发条件，不允许在 `act()` 里隐式修改情绪。所有变更通过 `emotion.apply(delta, reason)` 单一入口。

## 记忆系统

- V1 用 JSON 文件，路径 `memory/<agent_id>.json`
- 写入仅追加（append-only），按天分片
- 每条事件包含 `{day, type, payload, source}`
- 查询接口：`memory.get_recent(agent_id, days=7, type=...)`
- 给 LLM 的上下文必须从记忆里**抽取**，不能直接喂全量历史

## Prompt 模板

- 路径 `agents/<archetype>/prompts/<task>.txt`
- 使用 `{{variable}}` 占位符（Jinja2）
- 必须定义对应的 Pydantic 输出 schema，并通过 `response_format` 强制返回
- 模板更改必须在 PR 描述里附上 diff 前后的样例对话

## 反思（Reflection）

每天结束时生成：

```yaml
daily_reflection:
  satisfaction: 0.0-1.0
  retention_intent: 0.0-1.0
  spending_intent: 0.0-1.0
  reason: "短文本，<= 60 字"
```

`reason` 字段必须可序列化、可分析，不允许长篇大论。
