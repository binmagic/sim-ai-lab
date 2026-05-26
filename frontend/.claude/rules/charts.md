---
paths:
  - "src/components/charts/**"
  - "src/**/Chart*.tsx"
  - "src/**/*Chart.tsx"
---

# ECharts 图表规则

## 技术选型

- 底层：`echarts@^5.5`
- React 封装：`echarts-for-react@^3.0.2`（`ReactECharts` 组件）
- 禁止直接操作 DOM（`echarts.init()`），统一使用 `ReactECharts`

## 组件结构

```text
src/components/charts/
├── EconomyChart.tsx         # Source/Sink/Net 趋势折线图
├── RetentionChart.tsx       # D1-D30 留存曲线
├── RevenueChart.tsx         # ARPU/ARPPU/LTV 趋势
├── LifecycleChart.tsx       # 玩家阶段分布堆叠面积图
├── GachaDistChart.tsx       # 抽卡成本分布直方图
├── AgentEmotionChart.tsx    # Agent 情绪雷达图
├── PopulationChart.tsx      # 人群构成饼图 / 堆叠柱状图
└── shared/
    ├── ChartContainer.tsx   # 通用容器（loading / empty / error 状态）
    └── chartTheme.ts        # ECharts 主题与颜色常量
```

## 组件模板

```typescript
import ReactECharts from "echarts-for-react";
import type { EChartsOption } from "echarts";
import { useMemo } from "react";
import { CHART_COLORS } from "./shared/chartTheme";

interface EconomyChartProps {
  data: { day: number; source: number; sink: number; net: number }[];
  loading?: boolean;
  height?: number;
}

export function EconomyChart({ data, loading = false, height = 400 }: EconomyChartProps) {
  const option = useMemo<EChartsOption>(() => ({
    tooltip: { trigger: "axis", axisPointer: { type: "cross" } },
    legend: { data: ["产出", "消耗", "净值"], top: 10 },
    grid: { left: 60, right: 40, top: 50, bottom: 40 },
    xAxis: { type: "category", data: data.map((d) => `Day ${d.day}`) },
    yAxis: { type: "value" },
    series: [
      { name: "产出", type: "line", data: data.map((d) => d.source), color: CHART_COLORS.success },
      { name: "消耗", type: "line", data: data.map((d) => d.sink), color: CHART_COLORS.danger },
      { name: "净值", type: "line", data: data.map((d) => d.net), areaStyle: {}, color: CHART_COLORS.primary },
    ],
  }), [data]);

  return (
    <ReactECharts
      option={option}
      showLoading={loading}
      style={{ height }}
      opts={{ renderer: "canvas" }}
    />
  );
}
```

## 图表类型对照

| 数据场景 | 推荐图表 | `series.type` |
|----------|----------|---------------|
| 时间趋势 | 折线图 | `line` |
| 分布统计 | 柱状图 / 直方图 | `bar` |
| 占比构成 | 饼图 | `pie` |
| 多维对比 | 雷达图 | `radar` |
| 阶段流转 | 桑基图 | `sankey` |
| 热力分布 | 热力图 | `heatmap` |
| 多系列堆叠 | 堆叠面积图 | `line` + `stack` |

## 颜色规范

颜色统一定义在 `shared/chartTheme.ts`，禁止在组件中硬编码颜色值：

```typescript
// shared/chartTheme.ts
export const CHART_COLORS = {
  primary: "#1677ff",    // Ant Design primary blue
  success: "#52c41a",
  warning: "#faad14",
  danger: "#ff4d4f",
  purple: "#722ed1",
  cyan: "#13c2c2",
  series: ["#1677ff", "#52c41a", "#faad14", "#ff4d4f", "#722ed1", "#13c2c2"],
} as const;
```

## 性能规则

| 数据量 | 策略 |
|--------|------|
| < 1000 点 | 直接渲染 |
| 1000–10000 点 | `sampling: "lttb"` |
| > 10000 点 | `large: true` + `largeThreshold: 5000` + `dataZoom` |

```typescript
// 大数据集示例
series: [{
  type: "line",
  large: true,
  largeThreshold: 5000,
  sampling: "lttb",
  data: bigData,
}]
```

## option 缓存

用 `useMemo` 缓存 option 对象，避免每次渲染重新构建：

```typescript
const option = useMemo<EChartsOption>(() => ({
  // ...
}), [data]); // 仅在 data 变化时重新计算
```

## 动态更新

增量更新使用 `notMerge={false}`（默认），全量替换用 `notMerge={true}`：

```typescript
<ReactECharts option={option} notMerge={false} />
```

## 禁止事项

- 禁止在图表组件中调用 API（数据由父组件通过 props 传入）
- 禁止使用 `echarts.init()` 直接操作 DOM
- 禁止在图表组件中引用 Zustand store
- 禁止硬编码颜色值（使用 `CHART_COLORS` 常量）
- 禁止在图表组件内部做数据聚合计算（由父组件或 hook 处理后传入）
