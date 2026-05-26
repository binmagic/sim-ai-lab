# 页面路由参考

## 路由总览

| 路由 | 页面标题 | 功能描述 | 核心组件 |
|------|----------|----------|----------|
| `/dashboard` | 总览 | 实验状态汇总、运行中模拟、成本统计 | StatCard, RunningList, CostChart |
| `/experiments` | 实验管理 | 实验列表、创建 / 启动 / 删除 / 对比 | ExperimentTable, ExperimentForm |
| `/experiments/[id]` | 实验详情 | 配置查看、运行历史、结果对比 | ConfigViewer, RunHistory |
| `/simulation` | 模拟监控 | 实时进度、资源曲线、生命周期分布 | ProgressBar, EconomyChart, LifecycleChart |
| `/agents` | Agent 管理 | 模板列表、人格配置、Prompt 编辑 | AgentTable, AgentTemplateForm, ConfigEditor |
| `/economy` | 经济分析 | Source/Sink 趋势、通胀检测、资源缺口 | EconomyChart, InflationAlert |
| `/revenue` | 收入分析 | ARPU/ARPPU/LTV、付费率、收入构成 | RevenueChart, PayRateChart |
| `/community` | 社区情绪 | 舆情趋势、热点话题、Agent 发言时间线 | SentimentChart, TopicList |
| `/reports` | 分析报告 | 报告列表、在线预览、下载 | ReportTable, ReportViewer |
| `/models` | 模型管理 | LLM 提供商状态、任务路由、成本统计 | ProviderCard, RoutingTable |

## 页面详细设计

### /dashboard — 总览面板

核心指标卡片（StatCard × 4）：
- 实验总数 / 运行中 / 已完成
- Agent 总数
- LLM 调用次数 / 成本（本月）
- 最近一次模拟状态

图表：
- 最近 7 天实验运行趋势（折线图）
- LLM 成本分布（饼图，按 provider 拆分）

最近实验列表（最新 5 条，含状态 badge）

---

### /experiments — 实验管理

功能：
- 表格展示所有实验（name, version, status, created_at）
- 创建实验：name + version + config_path（YAML 路径）
- 启动实验 → 调用 `simulationService.run(id)`
- 删除实验（二次确认 Modal）
- 批量对比（选中多个实验，横向对比关键指标）

状态流转：`pending → running → completed / failed`

---

### /experiments/[id] — 实验详情

功能：
- 实验基本信息（name, version, created_at）
- YAML 配置只读预览（Monaco Editor，`readOnly: true`）
- 运行历史列表（每次 run 的 seed、耗时、状态）
- 快速跳转到对应报告

---

### /simulation — 模拟监控

功能：
- 进度条（`currentDay / totalDays`，来自 `useSimulationStore`）
- 实时资源曲线（EconomyChart，轮询或 WebSocket）
- Agent 阶段分布堆叠面积图（LifecycleChart）
- 控制按钮：暂停 / 继续 / 停止

数据来源：WebSocket `ws://localhost:8000/ws/simulation/:id` 或 `/api/simulation/status/:id` 轮询（5s）

---

### /agents — Agent 管理

功能：
- Agent 模板表格（archetype, monthly_budget, profile 评分）
- 编辑 Agent 画像（滑块表单，0–1 范围）
- Monaco 编辑器编辑 YAML 配置（实时校验）
- Prompt 模板编辑与样例对话预览

画像类型：`f2p | low_spender | mid_spender | whale | hardcore | collector | social | streamer | guild_leader`

---

### /economy — 经济分析

图表：
- Source / Sink / Net 时间序列（EconomyChart，多系列折线）
- 资源类型分布（堆叠柱状图，按 currency_type 拆分）
- 通胀预警区域标注（净值持续为正超过阈值时高亮）

指标卡片：
- 平均日净产出
- 通胀率
- Sink 覆盖率

---

### /revenue — 收入分析

图表：
- ARPU / ARPPU 趋势折线图
- LTV 曲线（按画像分组）
- 付费率趋势
- 收入来源构成（卡池 / 礼包 / 月卡 / 通行证，饼图）

指标卡片：
- 累计收入
- 付费玩家数
- 平均 LTV

---

### /community — 社区情绪

图表：
- 整体情绪趋势（satisfaction 均值曲线，折线图）
- 热点话题词云（按频次）
- Agent 社区发言时间线（按 day 展示代表性发言）

筛选：按画像类型筛选情绪数据

---

### /reports — 分析报告

功能：
- 报告列表（experiment_id, type, format, created_at）
- 类型筛选：`economy | revenue | retention | lifecycle | activity`
- 格式筛选：`markdown | html | pdf`
- 在线 Markdown / HTML 预览（Modal 内嵌）
- PDF 下载（`/api/reports/:id/download`）

---

### /models — LLM 模型管理

功能：
- 各 Provider 状态卡片（可用 / 不可用 / 延迟 ms）
- 任务路由表（task → provider 映射，可编辑下拉）
- 模型调用统计（次数 / 成本 / 平均延迟，按 provider 分组）

Provider 列表：`openai | claude | kimi | deepseek | minimax | glm`

默认路由：

| 任务 | 默认模型 |
|------|----------|
| `player_agent` | deepseek |
| `economy_analysis` | openai |
| `design_review` | claude |
| `community_analysis` | kimi |
| `social_agent` | minimax |

---

## Sidebar 导航结构

```text
Sidebar 菜单（Ant Design Menu）：
├── 总览          /dashboard       DashboardOutlined
├── 实验          /experiments     ExperimentOutlined
├── 模拟          /simulation      PlayCircleOutlined
├── Agent         /agents          TeamOutlined
├── 分析
│   ├── 经济      /economy         FundOutlined
│   ├── 收入      /revenue         DollarOutlined
│   └── 社区      /community       CommentOutlined
├── 报告          /reports         FileTextOutlined
└── 模型          /models          RobotOutlined
```

路由常量定义在 `@/constants/routes.constants.ts`。
