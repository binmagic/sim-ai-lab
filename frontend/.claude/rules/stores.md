---
paths:
  - "src/stores/**"
---

# Zustand Store 规则

## 已有 Store 清单

| Store | 文件 | 职责 |
|-------|------|------|
| `useExperimentStore` | `experiment.store.ts` | 实验列表、当前实验、状态更新 |
| `useSimulationStore` | `simulation.store.ts` | 模拟运行状态、进度、Agent 数量 |
| `useAgentStore` | `agent.store.ts` | Agent 模板管理（upsert） |
| `useLLMStore` | `llm.store.ts` | LLM 提供商列表、任务路由表 |
| `useReportStore` | `report.store.ts` | 报告列表管理 |

## 文件命名

`<domain>.store.ts`，一个文件对应一个业务域。

## 结构模板

```typescript
import { create } from "zustand";

// 1. 导出实体类型（供 services 层 import type 引用）
export interface Entity {
  id: string;
  // ...
}

// 2. 定义 Store 接口（不导出）
interface DomainStore {
  // 状态
  items: Entity[];
  current: Entity | null;
  // 动作（动词命名）
  setItems: (list: Entity[]) => void;
  setCurrent: (item: Entity | null) => void;
}

// 3. 创建 Store（命名导出，use 前缀）
export const useDomainStore = create<DomainStore>((set) => ({
  items: [],
  current: null,
  setItems: (list) => set({ items: list }),
  setCurrent: (item) => set({ current: item }),
}));
```

## 职责划分

| 放入 Zustand | 不放入 Zustand |
|--------------|----------------|
| UI 交互状态（选中项、筛选条件、展开收起） | 可从 API 获取的服务端数据（用 TanStack Query） |
| 跨组件共享的客户端状态 | 仅组件内部使用的临时状态（用 `useState`） |
| 需要持久化的用户偏好 | 表单填写中的临时值（用 React Hook Form） |
| 模拟运行进度（WebSocket 推送） | 派生数据（用 selector 或 `useMemo` 计算） |

## Selector 使用

```typescript
// 正确：细粒度 selector，避免不必要的重渲染
const current = useExperimentStore((s) => s.current);
const status = useExperimentStore((s) => s.current?.status);

// 错误：订阅整个 store
const store = useExperimentStore();
```

## 类型导出约定

Store 文件中导出的 `interface/type` 是**前端数据模型的唯一源**。Service 层通过 `import type` 引用：

```typescript
// services/experiments.ts
import type { Experiment } from "@/stores/experiment.store";
```

不要在 `src/types/` 中重复定义已在 store 中定义的实体类型。

## 中间件（按需使用）

- `persist`：用户偏好、主题设置、LLM 路由配置
- `devtools`：开发环境调试（生产环境不启用）
- `immer`：深层嵌套状态更新时使用

```typescript
import { create } from "zustand";
import { devtools } from "zustand/middleware";

export const useLLMStore = create<LLMStore>()(
  devtools(
    (set) => ({ ... }),
    { name: "LLMStore" }
  )
);
```

## 禁止事项

- 禁止在 store 中调用 API（API 调用在 service 层或 TanStack Query hooks 中）
- 禁止 store 之间循环依赖
- 禁止在 store 中存放派生数据（用 selector 或 `useMemo` 计算）
- 禁止在 store action 中直接 `get()` 读取其他 store 的状态
