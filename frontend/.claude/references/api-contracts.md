# API 接口契约参考

> 后端 FastAPI 提供的 REST API，前端通过 axios 调用。
> 完整 OpenAPI 文档：`http://localhost:8000/docs`

## Base URL 与代理

- 开发环境：`http://localhost:3000/api/:path*` → 代理到 `http://localhost:8000/api/:path*`
- 生产环境：由 `NEXT_PUBLIC_API_URL` 环境变量配置
- 所有 service 文件路径以 `/api/` 开头

---

## 实验 API（已实现）

| Method | Path | 描述 | 请求体 |
|--------|------|------|--------|
| GET | `/api/experiments` | 实验列表 | — |
| GET | `/api/experiments/:id` | 实验详情 | — |
| POST | `/api/experiments` | 创建实验 | `{name, version, config_path}` |
| DELETE | `/api/experiments/:id` | 删除实验 | — |

```typescript
// stores/experiment.store.ts 中定义
export interface Experiment {
  id: string;
  name: string;
  version: string;
  status: "pending" | "running" | "completed" | "failed";
  created_at: string; // ISO 8601
}

// POST /api/experiments 请求体
interface CreateExperimentPayload {
  name: string;
  version: string;
  config_path: string; // 相对于 configs/ 的 YAML 路径
}
```

---

## 模拟 API（已实现）

| Method | Path | 描述 | 请求体 / 参数 |
|--------|------|------|---------------|
| POST | `/api/simulation/run` | 启动模拟 | body: `{experiment_id, seed?}` |
| POST | `/api/simulation/stop` | 停止模拟 | query: `?experiment_id=` |
| POST | `/api/simulation/replay` | 回放模拟 | query: `?experiment_id=` |
| GET | `/api/simulation/status/:id` | 查询进度 | — |

```typescript
// POST /api/simulation/run 响应
interface RunSimulationResponse {
  task_id: string;
}

// GET /api/simulation/status/:id 响应
interface SimulationStatus {
  state: "idle" | "running" | "paused" | "completed";
  current_day: number;
  total_days: number;
  agent_count: number;
}
```

---

## 报告 API（已实现）

| Method | Path | 描述 |
|--------|------|------|
| GET | `/api/reports` | 报告列表 |
| GET | `/api/reports/:id` | 报告详情 |
| GET | `/api/reports/:id/download` | 下载报告文件 |

```typescript
// stores/report.store.ts 中定义
export interface Report {
  id: string;
  experiment_id: string;
  type: "economy" | "revenue" | "retention" | "lifecycle" | "activity";
  format: "markdown" | "html" | "pdf";
  url: string;
  created_at: string;
}
```

---

## Agent API（规划中）

| Method | Path | 描述 |
|--------|------|------|
| GET | `/api/agents/templates` | Agent 模板列表 |
| GET | `/api/agents/templates/:id` | 模板详情 |
| PUT | `/api/agents/templates/:id` | 更新模板 |
| GET | `/api/agents/:experiment_id/states` | 实验中 Agent 状态快照 |

```typescript
// stores/agent.store.ts 中定义
export interface AgentTemplate {
  id: string;
  archetype: string;
  monthly_budget: number;
  profile: Record<string, number>; // 0-1 范围的画像字段
}
```

---

## 配置 API（规划中）

| Method | Path | 描述 |
|--------|------|------|
| GET | `/api/configs` | 配置文件列表 |
| GET | `/api/configs/:path` | 读取 YAML 配置内容（返回字符串） |
| PUT | `/api/configs/:path` | 保存 YAML 配置 |

---

## 模型 API（规划中）

| Method | Path | 描述 |
|--------|------|------|
| GET | `/api/models/providers` | LLM 提供商列表与状态 |
| GET | `/api/models/routing` | 当前任务路由表 |
| PUT | `/api/models/routing` | 更新路由表 |
| GET | `/api/models/stats` | 调用统计（次数 / 成本 / 延迟） |

```typescript
// stores/llm.store.ts 中定义
export type LLMProvider = "openai" | "claude" | "kimi" | "deepseek" | "minimax" | "glm";

interface ProviderStatus {
  provider: LLMProvider;
  available: boolean;
  latency_ms: number;
}
```

---

## 通用响应格式

### 成功（单对象）

```json
{ "id": "...", "name": "...", ... }
```

### 成功（列表）

```json
[{ "id": "...", ... }, ...]
```

### 分页（规划中）

```json
{
  "data": [...],
  "total": 100,
  "page": 1,
  "page_size": 20
}
```

### 错误

```json
{
  "detail": "Experiment not found",
  "code": "EXPERIMENT_NOT_FOUND"
}
```

HTTP 状态码：`400`（参数错误）、`404`（资源不存在）、`422`（Pydantic 校验失败）、`500`（服务器错误）

---

## WebSocket（规划中）

实时模拟进度推送：

```
ws://localhost:8000/ws/simulation/:experiment_id
```

消息格式：

```typescript
type WSMessage =
  | { type: "progress"; data: { day: number; total_days: number; agent_count: number } }
  | { type: "completed"; data: { experiment_id: string } }
  | { type: "error"; data: { message: string } };
```

在 WebSocket 不可用时降级为轮询 `/api/simulation/status/:id`（间隔 5s）。
