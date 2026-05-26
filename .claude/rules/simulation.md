---
paths:
  - "backend/app/simulator/**"
---

# 模拟器规则

## 总原则

模拟器是**纯函数式数值计算层**，不依赖 LLM、不调用网络、不读环境变量。

- 输入：Pydantic Config + 当前 World State
- 输出：新的 World State + Event 列表
- 同样输入必须产生同样输出（除非显式注入 RNG）

## RNG 与确定性

- 所有随机数必须来自 `numpy.random.Generator` 实例
- Generator 由实验入口处用 `seed` 构造，沿调用链显式传递
- 禁止使用 `random.random()`、`numpy.random.rand()` 等全局 RNG
- 同一个实验在同一 seed 下必须可逐 tick 复现

## 时间与 tick

- 使用 SimPy 的 `Environment` 管理时间
- 时间单位统一为**天**（不是小时、不是 tick）
- 子系统如战斗的内部时间不暴露给 Agent 层

## 模块边界

| 模块 | 职责 | 禁止 |
|------|------|------|
| `economy/` | source/sink 结算、通胀检测 | 不模拟玩家决策 |
| `battle/` | 给定双方战力 → 胜率/时长/掉落 | 不读取 Agent 内部状态 |
| `growth/` | 等级/装备/技能成长曲线 | 不维护具体玩家实例 |
| `gacha/` | 概率模型（含保底/歪池/UP） | 不决定要不要抽 |
| `lifecycle/` | 玩家阶段判定与内容消耗 | 不写入 `reports/` |

模块之间通信通过 `Event` 对象，禁止直接调用对方内部函数。

## 配置驱动

- 所有公式中的常数（基础掉落率、保底次数、经验曲线系数等）必须来自 YAML
- 不允许 `damage = level * 1.2 + 5` 这样的硬编码
- 推荐定义 `EconomyConfig`、`GachaConfig` 等 Pydantic 模型集中管理

## 输出格式

每个模拟器 step 必须返回：

```python
class StepResult(BaseModel):
    day: int
    delta_inventory: dict[str, int]   # +source -sink
    events: list[Event]
    metrics: dict[str, float]         # 留给 analysis 层
```

写入 SQLite 由上层 orchestrator 统一负责，模拟器自身不做 I/O。

## 性能预算

- 10k agents × 365 天单次实验 < 5min（不含 LLM）
- 使用 `numpy` 向量化代替 Python 循环
- 必要时用 `pandas.DataFrame` 批量处理
- 性能回归测试见 `tests/perf/`

## 抽卡专项

抽卡模拟器输出必须包含分布指标：

```yaml
avg_cost: float
median_cost: float
p95_cost: float
pity_distribution: {n: count}   # 触发保底次数分布
```

不允许只返回单次抽卡结果——批量 N 次后给出统计量。

## 经济专项

每日必须输出净产出 `source - sink`，并按资源类型拆分。Sink 不足判定阈值需在 `EconomyConfig` 中配置，不能硬编码。
