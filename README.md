# sim-ai-lab

基于多 LLM Agent 的游戏经济与生命周期仿真平台。

---

## Config Center

游戏静态配置的内存数据库。把策划导出的 JSON 表加载为可查询的内存结构，对模拟器、Agent、分析层统一暴露查询接口。

> 定位：轻量级 In-Memory Game Config Database，不是 ORM，不依赖任何外部数据库。

### 快速开始

**1. 放入策划表**

把 JSON 文件放到 `data/config_tables/`，文件名即表名：

```
data/config_tables/
├── BuildingConfig.json
├── ItemConfig.json
└── HeroConfig.json
```

JSON 支持两种格式：

```json
// list 格式
[
  {"id": "15", "name": "无人机组装流水线", "group": 3, "type": 2}
]

// dict 格式（键即主键）
{
  "15": {"name": "无人机组装流水线", "group": 3, "type": 2}
}
```

**2. 加载**

```python
from pathlib import Path
from backend.app.config_center import ConfigManager

mgr = ConfigManager(Path("data"))
mgr.load_all()
```

**3. 查询**

```python
# 按 ID 获取（int 或 str 均可）
row = mgr.building.get(15)
row = mgr.building.get("15")

# 获取不存在时返回 None
row = mgr.building.get_or_none(999)

# 获取所有行
rows = mgr.building.all()

# 统计行数
count = mgr.building.count()
```

### 表名到属性名的映射规则

`ConfigManager` 通过 `__getattr__` 动态绑定，规则是去掉 `Config` 后缀并转为 snake_case：

| 文件名 | 属性 |
|---|---|
| `BuildingConfig.json` | `mgr.building` |
| `ItemConfig.json` | `mgr.item` |
| `HeroConfig.json` | `mgr.hero` |
| `DropConfig.json` | `mgr.drop` |
| `BuffConfig.json` | `mgr.buff` |

新增一张表只需把 JSON 放入目录并重新 `load_all()`，无需改代码。

---

### Schema（可选）

不注册 Schema 时，只有主键索引可用（`get` 正常工作）。注册 Schema 后可以解锁 `where`、`search` 和动态字段聚合。

**定义 Schema：**

```python
from backend.app.config_center.schema.base import BaseSchema

class BuildingSchema(BaseSchema):
    table_name = "BuildingConfig"

    # 启动时校验这些字段必须存在，缺失则报错
    required = ["id", "name", "type", "group"]

    # 声明索引字段，where() 才能用（O(1) 查找）
    indexed_fields = ["group", "type"]

    # 动态字段聚合：property1/property2/... → row.properties
    aggregate_fields = {
        "properties": "property",
        "need_resources": "need_resource",
    }

    # search() 模糊匹配的字段
    searchable_fields = ["name"]
```

**注册并加载：**

```python
from backend.app.config_center.schema.registry import SchemaRegistry

registry = SchemaRegistry()
registry.register(BuildingSchema)

mgr = ConfigManager(Path("data"), schema_registry=registry)
mgr.load_all()
```

**Schema 字段说明：**

| 字段 | 默认值 | 说明 |
|---|---|---|
| `table_name` | `""` | 对应 JSON 文件名（去 `.json`） |
| `primary_key` | `"id"` | 主键字段名 |
| `required` | `["id"]` | 启动校验必填字段 |
| `indexed_fields` | `[]` | 可用于 `where()` 的字段 |
| `aggregate_fields` | `{}` | 动态字段聚合声明 |
| `searchable_fields` | `[]` | 可用于 `search()` 的字段 |
| `auto_aggregate` | `False` | 是否开启正则兜底聚合（一般不需要） |

---

### 查询接口

**where — 按条件过滤（需要声明 `indexed_fields`）**

```python
# 单条件，O(1)
buildings = mgr.building.where(group=2)

# 多条件，取交集
buildings = mgr.building.where(group=2, type=3)
```

未声明索引的字段调用 `where()` 会抛 `IndexNotFoundError` 并提示如何修复。

**search — 模糊查询（需要声明 `searchable_fields`）**

```python
# 子串匹配，O(n)
results = mgr.building.search(name="无人机")
results = mgr.building.search(name="流水线")
```

---

### 动态字段聚合

策划表常有 `property1 / property2 / property3 / ...` 这类编号字段。声明 `aggregate_fields` 后可以自动聚合为列表，后续新增 `property4` 不需要改代码：

```python
# JSON 原始数据
# {"property1": "成品属性+5%", "property2": "舰队无人机速度+10%", "property3": "索敌范围+15%"}

row = mgr.building.get(15)
row.properties
# → ["成品属性+5%", "舰队无人机速度+10%", "索敌范围+15%"]

row.need_resources
# → ["iron:100", "crystal:50"]  （None/空值自动跳过）

# 原始字段仍然可以访问
row.property1  # → "成品属性+5%"
```

---

### Repository（可选）

需要语义化方法时，继承 `BaseRepository` 并注册：

```python
from backend.app.config_center.repository.base import BaseRepository
from backend.app.config_center.repository.registry import RepositoryRegistry

class BuildingRepository(BaseRepository):
    table_name = "BuildingConfig"

    def find_industrial(self):
        return self.where(group=2)

    def find_by_type(self, type_: int):
        return self.where(type=type_)

repo_registry = RepositoryRegistry()
repo_registry.register(BuildingRepository)

mgr = ConfigManager(Path("data"), schema_registry=registry, repo_registry=repo_registry)
mgr.load_all()

mgr.building.find_industrial()
```

---

### 实验快照

快照保证实验结果可复现——半年后用同一份配置重跑得到相同结果。

```python
# 实验开始前，保存当前所有表的快照
snap_dir = mgr.snapshot("exp_001")
# → data/snapshots/exp_001/  （含所有 JSON 原文 + manifest.json）

# 半年后复盘：切换到快照版本
replay = mgr.for_experiment("exp_001")
replay.load_all()

row = replay.building.get(15)  # 读到的是当时的数据
```

快照目录结构：

```
data/snapshots/
└── exp_001/
    ├── manifest.json        ← 创建时间、来源路径、表文件列表
    ├── BuildingConfig.json
    ├── ItemConfig.json
    └── HeroConfig.json
```

同一个 `experiment_id` 重复快照会抛 `SnapshotError`，避免误覆盖历史数据。

---

### 热重载（开发期）

```python
# 重载单张表（修改 JSON 后立即生效，无需重启）
mgr.reload("BuildingConfig")

# 重载所有表
mgr.reload()
```

---

### 三个层次对比

| 层次 | 操作 | 解锁能力 |
|---|---|---|
| 零配置 | 只放 JSON | `get` / `get_or_none` / `all` / `count` |
| 注册 Schema | `registry.register(XxxSchema)` | `where` / `search` / 动态聚合 / 启动校验 |
| 注册 Repository | `repo_registry.register(XxxRepository)` | 语义化方法（`find_by_group` 等） |

绝大多数情况只需要前两层。

---

### 异常一览

| 异常 | 触发时机 |
|---|---|
| `SchemaValidationError` | 启动时某行缺少 `required` 字段 |
| `TableNotFoundError` | 访问未加载的表 |
| `RowNotFoundError` | `get()` 的 id 不存在 |
| `IndexNotFoundError` | `where()` 的字段未在 `indexed_fields` 声明 |
| `SnapshotError` | 快照目录不存在 / 重复创建 / experiment_id 未注册 |

所有异常均继承自 `ConfigError`，可统一捕获：

```python
from backend.app.config_center.exceptions import ConfigError

try:
    mgr.building.get(999)
except ConfigError as e:
    print(e)
```

---

### 目录结构

```
backend/app/config_center/
├── exceptions.py
├── models/          config_row.py, config_table.py
├── loader/          json_loader.py
├── schema/          base.py, registry.py
├── store/           table_store.py
├── index/           index_manager.py
├── query/           query_engine.py
├── cache/           runtime_cache.py
├── repository/      base.py, registry.py
├── snapshot/        snapshot_manager.py
├── version/         version_manager.py
└── manager/         config_manager.py

data/
├── config_tables/   ← 策划 JSON 表放这里
└── snapshots/       ← 实验快照（自动生成）

tests/unit/config_center/
└── 104 个单元测试
```

---

## Simulation Core

仿真核心引擎，驱动一个"游戏数字孪生世界"逐日运行。

> 定位：Config Center 提供数据，Simulation Core 让世界转起来，Analysis Engine 读取结果做分析。

```
Config Center
      ↓
SimulationRunner
      ↓
TimelineEngine（tick × N 天）
      ↓
EconomyEngine → GrowthEngine → LifecycleEngine
      ↓
ResultCollector → data/sim_results/<run_id>.parquet
      ↓
Analysis Engine
```

### 快速开始

**1. 编写或使用默认场景配置**

场景文件放在 `configs/simulation/`，所有数值参数在此定义，代码中不硬编码：

```yaml
# configs/simulation/baseline_v1.yaml
duration_days: 90
seed: 42

population:
  size: 100          # 合成玩家数量
  archetype: "f2p"
  daily_exp_base: 150.0
  churn_base_rate: 0.005
  satisfaction_decay: 0.002

economy:
  daily_gold_source: 1000
  sink_ratio: 0.75
  inflation_threshold: 0.2

growth:
  max_level: 100
  exp_per_level: 1000.0
  exp_scale: 1.1
  power_per_level: 50.0

lifecycle:
  newcomer_days: 7
  growth_days: 30
  stable_days: 90
  burnout_threshold: 0.3
  churn_threshold: 0.1
```

**2. 代码调用**

```python
from app.simulator.runners.simulation_runner import SimulationRunner

runner = SimulationRunner()
result = runner.run(
    scenario_path="configs/simulation/baseline_v1.yaml",
    days=90,   # 覆盖 YAML 中的 duration_days（可选）
    seed=42,   # 覆盖 seed（可选）
)

print(result.run_id)          # → "a3f9c12b"（随机 8 位 ID）
print(result.snapshot_count)  # → 9000（100 玩家 × 90 天）
print(result.result_path)     # → "data/sim_results/a3f9c12b.parquet"
```

**3. HTTP API**

启动后端后调用：

```bash
# 运行仿真
curl -X POST http://localhost:8000/api/simulation/run \
  -H 'Content-Type: application/json' \
  -d '{"scenario": "configs/simulation/baseline_v1.yaml", "seed": 42, "days": 30}'

# 响应
{
  "run_id": "a3f9c12b",
  "days": 30,
  "population_size": 100,
  "snapshot_count": 3000,
  "result_path": "data/sim_results/a3f9c12b.parquet"
}

# 查看某天的快照（用于 Dashboard 预览）
curl "http://localhost:8000/api/simulation/a3f9c12b/snapshots?day=7"
```

### 结果数据结构

每次仿真产出一个 Parquet 文件，每行是一条 `(day, agent_id)` 快照，共 13 个字段：

| 字段 | 类型 | 说明 |
|---|---|---|
| `day` | int | 游戏天（1-indexed） |
| `agent_id` | str | 玩家 ID（`p00000`…） |
| `active` | bool | 是否仍在游戏（流失后永久 False） |
| `gold` | float | 当前金币余额 |
| `diamond` | float | 当前钻石余额 |
| `gold_income` | float | 当日金币收入（per player） |
| `gold_cost` | float | 当日金币消耗 |
| `net_output` | float | 净产出（income - cost） |
| `inflation_rate` | float | 当日通胀率 |
| `level` | int | 当前等级 |
| `combat_power` | float | 当前战力 |
| `total_exp` | float | 累计经验 |
| `stage` | str | 生命周期阶段（newcomer / growth / stable / burnout / churned） |
| `content_completion_rate` | float | 内容完成率 [0, 1] |
| `graduation_days` | float | 预计毕业剩余天数 |

用 pandas 直接读取：

```python
import pandas as pd

df = pd.read_parquet("data/sim_results/a3f9c12b.parquet")

# 查看第 30 天所有玩家状态
day30 = df[df["day"] == 30]

# 各阶段玩家占比
print(day30["stage"].value_counts(normalize=True))
```

### 确定性与可复现

相同 `seed` 两次运行产出完全一致的 Parquet 文件（MD5 相同）：

```python
r1 = runner.run("configs/simulation/baseline_v1.yaml", days=30, seed=42)
r2 = runner.run("configs/simulation/baseline_v1.yaml", days=30, seed=42)
# r1.result_path 和 r2.result_path 的内容逐字节相同
```

### 引擎体系

| 引擎 | 文件 | 职责 |
|---|---|---|
| `EconomyEngineAdapter` | `simulator/engines/economy.py` | 每日资源产出/消耗，更新 `economy_state` 并发布 `ResourceEvent` |
| `GrowthEngineAdapter` | `simulator/engines/growth.py` | 按玩家每日经验累积等级和战力 |
| `LifecycleEngineAdapter` | `simulator/engines/lifecycle.py` | 满意度/留存意愿衰减，阶段判定，流失粘滞 |

底层引擎（`simulator/{economy,growth,lifecycle}/engine.py`）是纯函数式三元组 `(Config, Engine, Result)`，适配器层负责读写 `SimulationContext`，原引擎代码不受影响。

### 事件系统

引擎通过 `EventBus` 通信，外部代码可以订阅任意事件类型：

```python
from app.simulator.events.base import ResourceEvent
from app.simulator.events.event_bus import EventBus

bus = EventBus()
log = []

bus.subscribe(ResourceEvent, log.append)
# 仿真运行后 log 里会有每日的资源事件
```

内置事件类型：`ResourceEvent` / `BuildingEvent` / `BattleEvent` / `GachaEvent` / `ActivityEvent`。

### 目录结构

```
backend/app/simulator/
├── core/            base_engine.py（BaseEngine 抽象接口）
├── context/         state.py, simulation_context.py
├── events/          base.py（事件类型）, event_bus.py
├── timeline/        timeline_engine.py（tick 推进）
├── scheduler/       scheduler.py（heapq 延迟事件）
├── engines/         economy.py, growth.py, lifecycle.py（适配器）
├── collectors/      daily_snapshot.py, result_collector.py
├── results/         simulation_result.py, result_store.py
├── runners/         simulation_runner.py（主入口）
│
│   ← 以下为原有纯函数式引擎，不参与 Context 编排
├── economy/         engine.py
├── growth/          engine.py
├── battle/          engine.py
├── lifecycle/       engine.py
├── gacha/           simulator.py
└── revenue/         engine.py

configs/simulation/
└── baseline_v1.yaml

data/sim_results/    ← 仿真结果 Parquet/JSONL（不入库）
```

---

## Analysis Engine

读取仿真结果，输出 4 个维度的结构化分析报告。

> 定位：仿真结束后的数据分析师，对应设计文档 §23 的四个分析维度。

### 4 个分析维度

| 维度 | 文件 | 分析内容 |
|---|---|---|
| **资源曲线** | `analysis/economy.py` | 每日人均金币收支时序、平均通胀率、Sink 赤字天数、经济健康判断 |
| **成长曲线** | `analysis/growth_curve.py` | 等级/战力每日均值、最终等级百分位（P25/P50/P75/P95）、预计到顶天数 |
| **生命周期** | `analysis/lifecycle.py` | 各阶段占比、平均毕业天数、内容完成率、D1/D7/D14/D30 留存 |
| **资源断层** | `analysis/resource_gap.py` | 赤字天数、赤字率、最长连续赤字窗口、所有断层区间列表 |

### 快速开始

**代码调用**

```python
from app.analysis.service import AnalysisService

service = AnalysisService()
report = service.run(
    run_id="a3f9c12b",
    result_path="data/sim_results/a3f9c12b.parquet",
)

# 资源曲线
print(report.economy.avg_inflation_rate)    # → 0.25
print(report.economy.is_healthy)            # → True
print(report.economy.sink_deficit_days)     # → 0

# 成长曲线
print(report.growth_curve.avg_final_level)  # → 28
print(report.growth_curve.avg_days_to_max)  # → 312.5
pct = report.growth_curve.level_percentiles_final_day
print(pct.p50)                              # → 27（中位数等级）

# 生命周期 + 留存
lc = report.lifecycle
print(lc.d1, lc.d7, lc.d14, lc.d30)       # → 1.0, 0.97, 0.94, 0.88
print(lc.churn_rate)                        # → 0.12

# 资源断层
gap = report.resource_gap
print(gap.deficit_days)                     # → 3
print(gap.max_consecutive_deficit)          # → 2
for w in gap.gap_windows:
    print(f"Day {w.start_day}–{w.end_day}，avg 赤字 {w.avg_deficit:.1f}")
```

**一键跑通完整管线（代码）**

```python
from app.simulator.runners.simulation_runner import SimulationRunner
from app.analysis.service import AnalysisService

result = SimulationRunner().run("configs/simulation/baseline_v1.yaml", days=90, seed=42)
report = AnalysisService().run(result.run_id, result.result_path)
```

**HTTP API**

```bash
# Step 1：运行仿真，拿到 run_id 和 result_path
SIM=$(curl -s -X POST http://localhost:8000/api/simulation/run \
  -H 'Content-Type: application/json' \
  -d '{"scenario":"configs/simulation/baseline_v1.yaml","seed":42,"days":90}')

RUN_ID=$(echo $SIM | python -c "import sys,json; d=json.load(sys.stdin); print(d['run_id'])")
RESULT_PATH=$(echo $SIM | python -c "import sys,json; d=json.load(sys.stdin); print(d['result_path'])")

# Step 2：运行分析
curl -X POST http://localhost:8000/api/analysis/run \
  -H 'Content-Type: application/json' \
  -d "{\"run_id\":\"$RUN_ID\",\"result_path\":\"$RESULT_PATH\"}" \
  | python -m json.tool
```

响应结构：

```json
{
  "run_id": "a3f9c12b",
  "economy": {
    "experiment_id": "a3f9c12b",
    "avg_inflation_rate": 0.25,
    "max_inflation_rate": 0.26,
    "sink_deficit_days": 0,
    "is_healthy": true,
    "daily_curve": [{"day": 1, "avg_gold_income": 987.5, ...}, ...]
  },
  "growth_curve": {
    "avg_final_level": 28.4,
    "avg_final_power": 1420.0,
    "avg_days_to_max": 312.5,
    "level_percentiles_final_day": {"p25": 25, "p50": 28, "p75": 31, "p95": 35},
    "daily_avg_level": [{"day": 1, "avg_level": 1.0, "avg_power": 50.0}, ...]
  },
  "lifecycle": {
    "avg_graduation_days": 86.3,
    "avg_content_completion": 0.62,
    "burnout_rate": 0.08,
    "churn_rate": 0.12,
    "d1": 1.0, "d7": 0.97, "d14": 0.94, "d30": 0.88
  },
  "resource_gap": {
    "deficit_days": 3,
    "deficit_rate": 0.033,
    "max_consecutive_deficit": 2,
    "avg_deficit_amount": -125.4,
    "gap_windows": [{"start_day": 45, "end_day": 46, "length": 2, "avg_deficit": -125.4}]
  }
}
```

### 单独使用各 Analyzer

每个 Analyzer 接受 `list[dict]`（DailySnapshot 记录），可以独立使用，无需走完整的 `AnalysisService`：

```python
import pandas as pd
from app.analysis.economy import EconomyAnalyzer
from app.analysis.resource_gap import ResourceGapAnalyzer

records = pd.read_parquet("data/sim_results/a3f9c12b.parquet").to_dict(orient="records")

economy_report = EconomyAnalyzer(inflation_threshold=0.3).analyze(records, "a3f9c12b")
gap_report = ResourceGapAnalyzer().analyze(records, "a3f9c12b")
```

### 目录结构

```
backend/app/analysis/
├── __init__.py         re-exports 所有 Analyzer + AnalysisService
├── economy.py          EconomyAnalyzer → EconomyReport（资源曲线）
├── growth_curve.py     GrowthCurveAnalyzer → GrowthCurveReport（成长曲线）
├── lifecycle.py        LifecycleAnalyzer → LifecycleReport（生命周期 + D-retention）
├── resource_gap.py     ResourceGapAnalyzer → ResourceGapReport（资源断层）
└── service.py          AnalysisService（编排 4 个 Analyzer）

tests/unit/
├── test_analysis_economy.py
├── test_analysis_growth_curve.py
├── test_analysis_lifecycle.py
└── test_analysis_resource_gap.py

tests/integration/
└── test_simulation_runner_e2e.py  ← 端到端管线 + 确定性验证
```

---

## 测试

从仓库根目录运行（`conftest.py` 会自动将 `backend/` 加入 PYTHONPATH）：

```bash
# 全量测试（单元 + 集成）
pytest tests/ -v

# 仅单元测试
pytest tests/unit/ -v

# 仅集成测试（包含端到端确定性验证）
pytest tests/integration/test_simulation_runner_e2e.py -v

# 旧引擎测试（验证无回退）
pytest tests/unit/test_economy_engine.py tests/unit/test_battle_engine.py tests/unit/test_gacha_simulator.py -v
```

当前测试覆盖：**224 个测试，全部通过。**
