# AI Game Economy Lab — Frontend (Next.js 15)

> 父项目 CLAUDE.md 覆盖了全局架构与后端规范，本文件仅补充前端专属上下文。
> 父项目文档：@../CLAUDE.md

## 项目概览

本前端为 AI Game Economy Lab 的可视化 Dashboard，功能包括：

- 实验创建与管理
- 模拟运行监控（实时进度、资源曲线）
- 经济 / 收入 / 留存 / 生命周期图表
- Agent 模板与 Prompt 配置
- LLM 模型路由管理
- 自动分析报告查看与下载

## 技术栈

| 模块 | 技术 | 版本 |
|------|------|------|
| Framework | Next.js (App Router) | 15.0.0 |
| Language | TypeScript (strict) | ≥5.4 |
| UI | Ant Design | ≥5.17 |
| 客户端状态 | Zustand | ≥4.5 |
| 服务端状态 | TanStack Query | ≥5.40 |
| 图表 | ECharts + echarts-for-react | ≥5.5 |
| 表单 | React Hook Form | ≥7.51 |
| 配置编辑器 | Monaco Editor | ≥4.6 |
| 样式 | TailwindCSS | ≥3.4 |
| HTTP | Axios | ≥1.7 |
| 认证 | NextAuth | ≥4.24 |
| 日期 | dayjs | ≥1.11 |

## 目录结构

```text
src/
├── app/                  # Next.js App Router（layout.tsx + page.tsx）
│   ├── layout.tsx        # 根布局：Providers + Sidebar
│   ├── dashboard/
│   ├── experiments/
│   ├── simulation/
│   ├── agents/
│   ├── economy/
│   ├── revenue/
│   ├── community/
│   ├── reports/
│   └── models/
├── components/           # 通用可复用组件
│   ├── charts/           # ECharts 图表组件
│   ├── forms/            # 表单组件
│   ├── layout/           # Sidebar、Header、PageContainer
│   └── shared/           # 通用 UI 封装（StatusBadge、DataTable 等）
├── services/             # API 调用层（基于 axios）
├── stores/               # Zustand stores（按业务域拆分）
├── hooks/                # 自定义 React hooks
├── schemas/              # Zod schema（表单验证）
├── types/                # TypeScript 类型定义
├── constants/            # 常量（路由、枚举等）
├── layouts/              # 布局模板
├── styles/               # 全局样式、Tailwind 扩展
└── utils/                # 工具函数
```

## 开发命令

```bash
npm run dev          # 启动开发服务器（http://localhost:3000）
npm run build        # 生产构建
npm run start        # 生产服务器
npm run lint         # ESLint 检查
npm run type-check   # TypeScript 类型检查（tsc --noEmit）
```

## 路径别名

统一使用 `@/*` 指向 `./src/*`：

```typescript
import { useExperimentStore } from "@/stores/experiment.store";
import api from "@/services/api";
import { EconomyChart } from "@/components/charts/EconomyChart";
```

## API 代理

开发环境通过 Next.js rewrites 代理到后端（`next.config.js`）：

- 前端 `/api/:path*` → 后端 `NEXT_PUBLIC_API_URL/api/:path*`
- 默认后端地址：`http://localhost:8000`
- 生产环境通过 `NEXT_PUBLIC_API_URL` 环境变量配置

## 编码规范

### TypeScript

- 严格模式（`"strict": true`）
- 禁止 `any`，用 `unknown` + 类型守卫代替
- 所有 API 响应必须有对应 TypeScript interface
- 优先用 `interface` 定义对象形状，`type` 用于联合类型和别名

### 组件

- 函数组件 + hooks，禁止 class 组件
- Props 用 `interface` 定义，命名 `<ComponentName>Props`
- 命名导出（`export function ComponentName`）；`page.tsx` 例外，使用默认导出

### 命名约定

| 类型 | 规范 | 示例 |
|------|------|------|
| 组件文件 | `PascalCase.tsx` | `EconomyChart.tsx` |
| Hook 文件 | `use<Name>.ts` | `useSimulation.ts` |
| Store 文件 | `<domain>.store.ts` | `experiment.store.ts` |
| Service 文件 | `<domain>.ts`（复数） | `experiments.ts` |
| 类型文件 | `<domain>.types.ts` | `experiment.types.ts` |
| 常量文件 | `<domain>.constants.ts` | `routes.constants.ts` |

## 状态管理职责划分

| 状态类型 | 方案 |
|----------|------|
| 服务端数据（实验列表、报告等） | TanStack Query |
| 跨组件共享的客户端 UI 状态 | Zustand |
| 表单填写中的临时值 | React Hook Form |
| 组件内部临时状态 | useState |

禁止在 Zustand 中存放可从 API 直接获取的数据——那是 TanStack Query 的职责。

## 关键模式

### Service 层（已建立）

```typescript
// services/experiments.ts
import api from "./api";
import type { Experiment } from "@/stores/experiment.store";

export const experimentsService = {
  list: (): Promise<Experiment[]> =>
    api.get("/api/experiments").then((r) => r.data),
  get: (id: string): Promise<Experiment> =>
    api.get(`/api/experiments/${id}`).then((r) => r.data),
  create: (payload: { name: string; version: string; config_path: string }) =>
    api.post("/api/experiments", payload).then((r) => r.data),
  delete: (id: string) =>
    api.delete(`/api/experiments/${id}`).then((r) => r.data),
};
```

### Store 层（已建立）

```typescript
// stores/experiment.store.ts
import { create } from "zustand";

export interface Experiment {
  id: string;
  name: string;
  version: string;
  status: "pending" | "running" | "completed" | "failed";
  created_at: string;
}

interface ExperimentStore {
  experiments: Experiment[];
  current: Experiment | null;
  setExperiments: (list: Experiment[]) => void;
  setCurrent: (exp: Experiment | null) => void;
}

export const useExperimentStore = create<ExperimentStore>((set) => ({
  experiments: [],
  current: null,
  setExperiments: (list) => set({ experiments: list }),
  setCurrent: (exp) => set({ current: exp }),
}));
```

### TanStack Query + Service 配合

```typescript
// hooks/useExperiments.ts
import { useQuery } from "@tanstack/react-query";
import { experimentsService } from "@/services/experiments";

export function useExperiments() {
  return useQuery({
    queryKey: ["experiments"],
    queryFn: experimentsService.list,
  });
}
```

## 上下文引用

- 页面路由清单：@.claude/references/page-routes.md
- API 接口契约：@.claude/references/api-contracts.md
- 图表组件模式：@.claude/references/chart-components.md
