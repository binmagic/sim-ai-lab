---
paths:
  - "src/app/**"
  - "src/pages/**"
---

# 页面 / 路由规则

## 路由架构

使用 Next.js 15 **App Router**，`src/pages/` 目录保留但不新增路由（避免混用）。

```text
src/app/
├── layout.tsx                  # 根布局：Providers + AppLayout
├── page.tsx                    # 重定向到 /dashboard
├── dashboard/
│   └── page.tsx
├── experiments/
│   ├── page.tsx                # 实验列表
│   └── [id]/
│       └── page.tsx            # 实验详情
├── simulation/
│   └── page.tsx
├── agents/
│   └── page.tsx
├── economy/
│   └── page.tsx
├── revenue/
│   └── page.tsx
├── community/
│   └── page.tsx
├── reports/
│   └── page.tsx
└── models/
    └── page.tsx
```

完整页面功能说明见 @.claude/references/page-routes.md。

## 根布局（`app/layout.tsx`）

根布局负责注入全局 Providers：

```typescript
// app/layout.tsx
import { AntdRegistry } from "@ant-design/nextjs-registry";
import { QueryClientProvider } from "@tanstack/react-query";
import { AppLayout } from "@/components/layout/AppLayout";

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="zh-CN">
      <body>
        <AntdRegistry>
          <QueryClientProvider client={queryClient}>
            <AppLayout>{children}</AppLayout>
          </QueryClientProvider>
        </AntdRegistry>
      </body>
    </html>
  );
}
```

## page.tsx 规范

### 默认导出

App Router 要求 page.tsx 使用默认导出：

```typescript
export default function DashboardPage() { ... }
```

### Client vs Server Component

- 需要 hooks（useState/useEffect/store/TanStack Query）→ 顶部加 `"use client"`
- 纯静态展示或 SEO 优先 → 保持 Server Component，用 `fetch` 获取数据

### 页面结构模板

```typescript
"use client";

import { useQuery } from "@tanstack/react-query";
import { experimentsService } from "@/services/experiments";
import { PageContainer } from "@/components/layout/PageContainer";
import { LoadingState } from "@/components/shared/LoadingState";

export default function ExperimentsPage() {
  const { data, isLoading, isError } = useQuery({
    queryKey: ["experiments"],
    queryFn: experimentsService.list,
  });

  if (isLoading) return <LoadingState />;
  if (isError) return <div>加载失败</div>;

  return (
    <PageContainer title="实验管理">
      {/* 页面内容 */}
    </PageContainer>
  );
}
```

## 布局规则

- 所有页面共享 Sidebar 导航（`AppLayout` 内置）
- Sidebar 使用 Ant Design `Menu` 组件，路由常量来自 `@/constants/routes.constants.ts`
- 页面内容区域用 `PageContainer` 包装（统一标题 + 面包屑）
- 响应式：桌面端固定侧边栏，移动端可收起（Ant Design `Layout.Sider` 的 `collapsible`）

## 路由导航

```typescript
import { useRouter, usePathname } from "next/navigation";
import { ROUTES } from "@/constants/routes.constants";

// 路由常量定义
export const ROUTES = {
  DASHBOARD: "/dashboard",
  EXPERIMENTS: "/experiments",
  SIMULATION: "/simulation",
  AGENTS: "/agents",
  ECONOMY: "/economy",
  REVENUE: "/revenue",
  COMMUNITY: "/community",
  REPORTS: "/reports",
  MODELS: "/models",
} as const;
```

## 禁止事项

- 禁止在 `page.tsx` 中写大量业务逻辑（拆分到组件和 hooks）
- 禁止在 Server Component 中使用 Zustand store 或 TanStack Query hooks
- 禁止在 `src/pages/` 目录新增路由（统一使用 App Router）
- 禁止硬编码路由字符串（使用 `ROUTES` 常量）
- 禁止在页面层直接调用 `api.get/post`（通过 service + TanStack Query）
