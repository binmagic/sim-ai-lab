---
paths:
  - "src/services/**"
---

# API Service 层规则

## 已有模块

| 文件 | 导出 | 职责 |
|------|------|------|
| `api.ts` | `api`（默认导出） | Axios 实例（baseURL + timeout） |
| `experiments.ts` | `experimentsService` | 实验 CRUD |
| `simulation.ts` | `simulationService` | 模拟运行 / 停止 / 回放 |
| `reports.ts` | `reportsService` | 报告查询 |

待补充：`agents.ts`、`configs.ts`、`models.ts`

## Axios 实例

```typescript
// api.ts — 全局单例，所有请求从此出发
const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000",
  timeout: 30_000,
});
export default api;
```

扩展时在此文件添加拦截器（Token 注入、错误统一处理），不要在各 service 文件里单独处理。

## 文件命名

- 文件名：`<domain>.ts`（**复数**形式：`experiments.ts`，非 `experiment.ts`）
- 导出对象：`<domain>Service`（camelCase，如 `experimentsService`）

## 结构模板

```typescript
import api from "./api";
import type { Entity } from "@/stores/<domain>.store";

export const domainService = {
  list: (): Promise<Entity[]> =>
    api.get("/api/<path>").then((r) => r.data),

  get: (id: string): Promise<Entity> =>
    api.get(`/api/<path>/${id}`).then((r) => r.data),

  create: (payload: CreatePayload): Promise<Entity> =>
    api.post("/api/<path>", payload).then((r) => r.data),

  update: (id: string, payload: Partial<Entity>): Promise<Entity> =>
    api.put(`/api/<path>/${id}`, payload).then((r) => r.data),

  delete: (id: string): Promise<void> =>
    api.delete(`/api/<path>/${id}`).then((r) => r.data),
};
```

## 关键约定

- 所有路径以 `/api/` 开头（对应后端 FastAPI 路由前缀）
- 返回值类型必须显式标注 `Promise<T>`
- 使用 `.then((r) => r.data)` 解包 `AxiosResponse`
- 类型从 `@/stores/*.store.ts` 引入（Store 是前端类型源）
- 请求参数类型在 service 文件内定义（`CreatePayload` 等），不放 store

## 与 TanStack Query 配合

Service 函数作为 `queryFn` / `mutationFn` 传入：

```typescript
// hooks/useExperiments.ts
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { experimentsService } from "@/services/experiments";

export function useExperiments() {
  return useQuery({
    queryKey: ["experiments"],
    queryFn: experimentsService.list,
  });
}

export function useCreateExperiment() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: experimentsService.create,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["experiments"] }),
  });
}
```

## 禁止事项

- 禁止在组件中直接使用 `axios`（必须经过 service 层）
- 禁止在 service 中写业务逻辑（仅做 HTTP 封装）
- 禁止硬编码 baseURL（使用 `NEXT_PUBLIC_API_URL` 环境变量）
- 禁止在 service 中操作 Zustand store（数据写入 store 由调用方负责）
- 禁止在 service 中 `try/catch` 吞掉错误（让 TanStack Query 的 `onError` 处理）
