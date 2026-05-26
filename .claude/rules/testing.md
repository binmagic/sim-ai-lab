---
paths:
  - "tests/**"
  - "backend/tests/**"
---

# 测试规则

## 目录结构

```text
tests/
├── unit/             # 单元测试，模块级
├── integration/      # 多模块协作
├── perf/             # 性能回归
├── llm/              # LLM 决策测试（使用录制响应）
└── fixtures/         # 共享测试数据
```

## 命名

- 文件：`test_<module>.py`
- 函数：`test_<system>_<scenario>_<expected>`
  - 示例：`test_economy_inflation_detector_triggers_on_surplus`
  - 示例：`test_whale_agent_skips_low_tier_banner`
- 类（可选）：`Test<ClassName>`

## 结构

每个测试遵循 Arrange / Act / Assert：

```python
def test_gacha_pity_triggers_at_90():
    # Arrange
    config = GachaConfig(pity_count=90, base_rate=0.006)
    rng = numpy.random.default_rng(42)
    sim = GachaSimulator(config, rng)

    # Act
    _ = sim.pull_n(89)
    pity_pull = sim.pull_n(1)

    # Assert
    assert pity_pull.guaranteed is True
```

## 确定性

- 所有用到 RNG 的测试必须显式传 `seed`
- 禁止依赖文件系统、网络、当前时间、环境变量
- LLM 测试必须使用 `tests/llm/fixtures/*.json` 里录制的响应，不在 CI 调真实 API

## 必备测试

新增功能时必须覆盖：

| 类型 | 必备测试 |
|------|----------|
| 模拟器 | 边界值、确定性（同 seed 同输出）、性能基线 |
| Agent | 决策分支、情绪更新、记忆写入 |
| 配置 | Pydantic 校验失败用例 |
| 分析器 | 已知输入下的报告字段断言 |

## 回归

每个被修复的 bug 必须新增一个能复现原 bug 的测试，并在测试 docstring 里链接 issue 编号。

## 性能基线

`tests/perf/` 用 `pytest-benchmark`：

- 10k agents × 30 天纯模拟 < 30 秒
- 单次 Battle 计算 < 0.5ms
- 任何超过基线 20% 的 PR 必须显式说明原因
