# Agent 画像参考

所有玩家画像继承统一字段，差异在数值上。文件位于 `configs/agents/<type>.yaml`。

## 公共字段

```yaml
type: <archetype>                 # 必填：见下表
monthly_budget: int               # 月度预算（人民币）
resource_sensitivity: float       # 0-1，对资源缺口敏感度
quit_threshold: float             # 0-1，弃坑触发阈值
save_tendency: float              # 0-1，囤积倾向
gacha_desire: float               # 0-1，抽卡欲望
competitiveness: float            # 0-1，竞争欲
event_participation: float        # 0-1，活动参与度
meta_focus: float                 # 0-1，关注版本强度
collection_interest: float        # 0-1，收集欲
guild_dependency: float           # 0-1，社交粘性
community_activity: float         # 0-1，论坛/社区活跃度

emotion_baseline:                 # 情绪初始值
  satisfaction: 0.0-1.0
  frustration: 0.0-1.0
  motivation: 0.0-1.0
  excitement: 0.0-1.0

noise:                            # 实例化时的扰动幅度
  budget_sigma: 0.2               # 月预算的正态扰动系数
```

## 画像清单

| Archetype | 月预算 | 关键特征 |
|-----------|--------|----------|
| `f2p` | 0 | 资源敏感、长期规划、不付费 |
| `low_spender` | 30 | 活动驱动、轻度参与 |
| `mid_spender` | 200 | 看强度、要效率 |
| `whale` | 5000 | 收集+强度双满 |
| `hardcore` | 视情况 | 强度党，meta_focus=1.0 |
| `collector` | 视情况 | 收集党，collection_interest=1.0 |
| `social` | 视情况 | 社交党，guild_dependency=0.9 |
| `streamer` | 视情况 | 主播，对外影响力高 |
| `guild_leader` | 视情况 | 公会会长，对内组织力强 |

## 示例配置

### F2P

```yaml
# F2P 玩家画像：不付费，资源敏感，长期规划
type: f2p
monthly_budget: 0
resource_sensitivity: 0.9
quit_threshold: 0.5
save_tendency: 0.8
gacha_desire: 0.4
```

### 小 R（low_spender）

```yaml
# 小 R 玩家画像：月均 30 元，活动驱动
type: low_spender
monthly_budget: 30
competitiveness: 0.6
event_participation: 0.8
```

### 中 R（mid_spender）

```yaml
# 中 R 玩家画像：月均 200 元，关注强度与效率
type: mid_spender
monthly_budget: 200
meta_focus: 0.7
efficiency_focus: 0.8
```

### 鲸鱼（whale）

```yaml
# 鲸鱼玩家画像：月均 5000 元，收集与强度双满
type: whale
monthly_budget: 5000
power_priority: 1.0
collection_priority: 1.0
```

### 强度党（hardcore）

```yaml
# 强度党画像：极度关注版本强度，不在意收集
type: hardcore
meta_following: 1.0
collection_interest: 0.1
```

### 收集党（collector）

```yaml
# 收集党画像：极度关注收集，不在意强度
type: collector
collection_interest: 1.0
meta_following: 0.2
```

### 社交党（social）

```yaml
# 社交党画像：高度依赖公会与社区
type: social
guild_dependency: 0.9
community_activity: 1.0
```

## Memory 结构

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
    - {day: 15, amount: 200, banner: "limited_a"}
```

## Reflection 输出

每天结束写入：

```yaml
daily_reflection:
  satisfaction: 0.75
  retention_intent: 0.82
  spending_intent: 0.30
  reason: "今日通关三个副本，体验良好"
```

## 默认人群（`configs/populations/default.yaml`）

```yaml
f2p: 10000
low_spender: 5000
mid_spender: 1000
whale: 300
hardcore: 500
collector: 400
social: 800
streamer: 20
guild_leader: 50
```

## Prompt 示例（鲸鱼决策）

```text
你是一名重度氪金玩家。

当前：
  等级: 50
  钻石: 3000

新角色:
  T0

社区评价:
  非常强

你下月预算: 5000 元

返回 JSON:
{"action":"gacha","budget":<int>,"reason":"<= 30 字"}
```
