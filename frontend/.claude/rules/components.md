---
paths:
  - "src/components/**"
---

# 组件开发规则

## 目录结构

```text
src/components/
├── charts/              # ECharts 图表组件
│   ├── EconomyChart.tsx
│   ├── RetentionChart.tsx
│   ├── RevenueChart.tsx
│   ├── LifecycleChart.tsx
│   ├── GachaDistChart.tsx
│   ├── AgentEmotionChart.tsx
│   ├── PopulationChart.tsx
│   └── shared/
│       ├── ChartContainer.tsx   # 通用容器（loading/empty/error）
│       └── chartTheme.ts        # ECharts 主题配置
├── forms/               # 表单组件
│   ├── ExperimentForm.tsx
│   ├── AgentTemplateForm.tsx
│   └── ConfigEditor.tsx         # Monaco YAML 编辑器封装
├── layout/              # 布局组件
│   ├── AppLayout.tsx
│   ├── Sidebar.tsx
│   ├── Header.tsx
│   └── PageContainer.tsx        # 页面内容区（标题 + 面包屑）
└── shared/              # 通用 UI 封装
    ├── StatusBadge.tsx
    ├── DataTable.tsx
    └── LoadingState.tsx
```

## 基本结构规范

### 一文件一组件

每个组件独占一个文件，文件名 = 组件名（PascalCase）。

### 命名导出

```typescript
// 正确
export function EconomyChart({ data, loading }: EconomyChartProps) { ... }

// 错误（page.tsx 除外）
export default function EconomyChart() { ... }
```

`page.tsx` 使用默认导出（Next.js App Router 要求）。

### Props 接口

```typescript
interface EconomyChartProps {
  data: EconomyDataPoint[];
  loading?: boolean;
  height?: number;
  onDayClick?: (day: number) => void;
}

export function EconomyChart({
  data,
  loading = false,
  height = 400,
  onDayClick,
}: EconomyChartProps) {
  // ...
}
```

- 接口命名：`<ComponentName>Props`
- 可选 props 提供默认值
- 回调命名：`on<Event>`

## 组件分类

| 类型 | 特征 | 位置 |
|------|------|------|
| 纯展示 | 无内部状态，只接收 props | `shared/` |
| 容器组件 | 读取 store / 调用 TanStack Query | 页面内或 `layout/` |
| 图表组件 | 封装 ECharts option，数据由 props 传入 | `charts/` |
| 表单组件 | 集成 React Hook Form，提交回调由 props 传入 | `forms/` |

## Ant Design 使用

- 优先使用 Ant Design 内置组件，禁止重复造轮子
- Table / Form / Modal / Drawer / Tabs 等复杂组件直接用 antd
- 定制样式通过 TailwindCSS utility class 覆盖，不写内联 style
- 主题配置通过根布局的 `ConfigProvider` token 统一管理

## Monaco 编辑器

YAML 配置编辑使用 `@monaco-editor/react`：

```typescript
import Editor from "@monaco-editor/react";

export function ConfigEditor({ value, onChange }: ConfigEditorProps) {
  return (
    <Editor
      height="400px"
      language="yaml"
      value={value}
      onChange={(v) => onChange(v ?? "")}
      options={{ minimap: { enabled: false }, fontSize: 13 }}
    />
  );
}
```

## 禁止事项

- 禁止在组件内直接调用 `api.get/post`（通过 service 层或 TanStack Query）
- 禁止 class 组件
- 禁止用 `useEffect` 做数据获取（使用 TanStack Query `useQuery`）
- 禁止在 `shared/` 组件中引用 Zustand store（保持纯展示）
- 禁止 inline style（用 Tailwind 或 Ant Design token）
- 禁止在图表组件中引用 store（数据由父组件通过 props 传入）
