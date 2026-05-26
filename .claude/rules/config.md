---
paths:
  - "configs/**"
  - "experiments/**"
  - "backend/app/configs/**"
---

# 配置规则（YAML）

## 文件组织

```text
configs/
├── agents/                # 玩家画像
│   ├── f2p.yaml
│   ├── whale.yaml
│   └── ...
├── economy/               # 经济参数
│   ├── source.yaml
│   ├── sink.yaml
│   └── currency.yaml
├── gacha/                 # 卡池
│   └── banner_<id>.yaml
├── content/               # 关卡、活动、剧情
├── populations/           # 人群构成
│   └── default.yaml
└── schemas/               # Pydantic schema 镜像（可选）

experiments/
└── <scenario>_<version>.yaml   # 实验定义，引用上面的配置
```

## YAML 风格

- 缩进：2 空格
- 文件首行写一句注释说明用途
- 键名 `snake_case`
- 数值字段必须带单位注释（如 `# 单位：钻石`、`# 单位：天`）
- 概率字段范围 `[0.0, 1.0]`，键名以 `_prob` / `_rate` / `_chance` 结尾
- 货币字段以 `_budget` / `_cost` / `_price` 结尾

## 引用与覆盖

实验配置可以引用并覆盖基础配置：

```yaml
# experiments/gacha_v2.yaml
base:
  agents: configs/populations/default.yaml
  economy: configs/economy/source.yaml

overrides:
  gacha.pity_count: 80          # 原值 90
  agents.whale.monthly_budget: 6000
```

加载入口统一使用 `configs/loader.py:load_experiment(path)`，禁止业务代码里直接 `yaml.safe_load`。

## Schema 校验

所有配置必须有对应 Pydantic 模型：

- `configs/schemas/agent_profile.py`
- `configs/schemas/economy.py`
- `configs/schemas/gacha.py`
- `configs/schemas/experiment.py`

加载时强制 `model_validate`，失败立即报错并指出字段路径。

## Agent 画像必填字段

详见 @.claude/references/agent-profiles.md。最少字段：

```yaml
type: f2p | low_spender | mid_spender | whale | hardcore | collector | social | streamer | guild_leader
monthly_budget: int          # 月度预算（人民币）
resource_sensitivity: float  # 0-1
quit_threshold: float        # 0-1
gacha_desire: float          # 0-1
```

## 版本控制

- 任何调整数值的 PR 必须同时附上对比实验结果（`reports/<exp_id>/`）
- 不允许在 `main` 直接修改 `configs/agents/*.yaml`，必须经实验验证
- 实验 YAML 一经引用就视为"快照"，需要修改时另存为新版本（语义化命名 `_v2`）
