# 图表组件参考

## 技术栈

- `echarts@^5.5` — 核心渲染引擎
- `echarts-for-react@^3.0.2` — React 封装（`ReactECharts` 组件）
- 统一使用声明式 `option` prop，禁止直接 `echarts.init()` 操作 DOM

---

## 图表组件清单与数据接口

### 1. EconomyChart — 经济趋势图

- 类型：多系列折线图 + 净值面积
- 页面：`/economy`、`/simulation`

```typescript
interface EconomyDataPoint {
  day: number;
  source: number;       // 资源产出
  sink: number;         // 资源消耗
  net: number;          // 净值（source - sink）
  currency_type?: string;
}

interface EconomyChartProps {
  data: EconomyDataPoint[];
  loading?: boolean;
  height?: number;
}
```

---

### 2. RetentionChart — 留存曲线

- 类型：折线图，多系列（按画像分组）
- 页面：`/reports`（留存报告）

```typescript
interface RetentionData {
  archetype: string;
  d1: number;
  d3: number;
  d7: number;
  d14: number;
  d30: number;
}

interface RetentionChartProps {
  data: RetentionData[];
  loading?: boolean;
}
```

---

### 3. RevenueChart — 收入趋势图

- 类型：折线图（ARPU/ARPPU）+ 柱状图（日收入），双 Y 轴
- 页面：`/revenue`

```typescript
interface RevenueDataPoint {
  day: number;
  arpu: number;
  arppu: number;
  daily_revenue: number;
  pay_rate: number;     // 0-1
}

interface RevenueChartProps {
  data: RevenueDataPoint[];
  loading?: boolean;
  height?: number;
}
```

---

### 4. LifecycleChart — 生命周期分布

- 类型：堆叠面积图
- 页面：`/simulation`、`/reports`（生命周期报告）

```typescript
interface LifecycleDataPoint {
  day: number;
  newbie: number;       // 新手期
  growing: number;      // 成长期
  stable: number;       // 稳定期
  fatigued: number;     // 倦怠期
  churned: number;      // 流失
}

interface LifecycleChartProps {
  data: LifecycleDataPoint[];
  loading?: boolean;
  height?: number;
}
```

---

### 5. GachaDistChart — 抽卡成本分布

- 类型：直方图 + 统计标注线（avg / median / p95）
- 页面：`/economy`（抽卡分析）

```typescript
interface GachaDistData {
  bins: { range: [number, number]; count: number }[];
  avg_cost: number;
  median_cost: number;
  p95_cost: number;
}

interface GachaDistChartProps {
  data: GachaDistData;
  loading?: boolean;
}
```

---

### 6. AgentEmotionChart — Agent 情绪雷达

- 类型：雷达图
- 页面：`/agents`（画像详情）、`/community`

```typescript
interface EmotionRadar {
  archetype: string;
  satisfaction: number;   // 0-1
  frustration: number;    // 0-1
  motivation: number;     // 0-1
  excitement: number;     // 0-1
}

interface AgentEmotionChartProps {
  data: EmotionRadar[];   // 支持多画像对比
  loading?: boolean;
}
```

---

### 7. PopulationChart — 人群构成

- 类型：饼图（初始构成）+ 堆叠柱状图（随时间演变）
- 页面：`/dashboard`、`/simulation`

```typescript
interface PopulationDataPoint {
  day: number;
  f2p: number;
  low_spender: number;
  mid_spender: number;
  whale: number;
  hardcore: number;
  collector: number;
  social: number;
  churned: number;
}

interface PopulationChartProps {
  data: PopulationDataPoint[];
  mode?: "pie" | "stacked";   // 默认 stacked
  loading?: boolean;
}
```

---

## ECharts Option 通用配置

```typescript
// 所有图表共享的基础配置
const baseOption = {
  tooltip: { trigger: "axis", axisPointer: { type: "cross" } },
  legend: { top: 10 },
  grid: { left: 60, right: 40, top: 50, bottom: 40 },
  toolbox: {
    feature: {
      dataZoom: { yAxisIndex: "none" },
      saveAsImage: { title: "保存图片" },
    },
  },
};
```

---

## 颜色规范

```typescript
// src/components/charts/shared/chartTheme.ts
export const CHART_COLORS = {
  primary: "#1677ff",    // Ant Design primary blue
  success: "#52c41a",    // 绿色（产出、正向）
  warning: "#faad14",    // 黄色（预警）
  danger: "#ff4d4f",     // 红色（消耗、负向）
  purple: "#722ed1",
  cyan: "#13c2c2",
  series: [
    "#1677ff", "#52c41a", "#faad14",
    "#ff4d4f", "#722ed1", "#13c2c2",
  ],
} as const;
```

---

## 性能优化策略

| 数据量 | 策略 |
|--------|------|
| < 1000 点 | 直接渲染，无需优化 |
| 1000–10000 点 | `sampling: "lttb"` 降采样 |
| > 10000 点 | `large: true` + `largeThreshold: 5000` + `dataZoom` 组件 |

```typescript
// 大数据集配置示例
series: [{
  type: "line",
  large: true,
  largeThreshold: 5000,
  sampling: "lttb",
  data: bigData,
}],
dataZoom: [
  { type: "inside", start: 0, end: 20 },
  { type: "slider", start: 0, end: 20 },
],
```

---

## 响应式配置

图表容器使用固定高度或 `aspect-ratio`，`ReactECharts` 自动监听容器 resize：

```typescript
<ReactECharts
  option={option}
  opts={{ renderer: "canvas" }}
  style={{ height: height ?? 400, width: "100%" }}
  notMerge={false}
/>
```

---

## ChartContainer 通用容器

所有图表组件应包裹在 `ChartContainer` 中统一处理 loading / empty / error 状态：

```typescript
interface ChartContainerProps {
  loading?: boolean;
  empty?: boolean;
  error?: string | null;
  height?: number;
  children: React.ReactNode;
}
```
