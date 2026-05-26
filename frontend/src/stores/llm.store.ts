import { create } from "zustand";

export type LLMProvider =
  | "openai"
  | "claude"
  | "kimi"
  | "deepseek"
  | "minimax"
  | "glm";

interface LLMStore {
  activeProviders: LLMProvider[];
  taskRouting: Record<string, LLMProvider>;
  setActiveProviders: (providers: LLMProvider[]) => void;
  setTaskRoute: (task: string, provider: LLMProvider) => void;
}

export const useLLMStore = create<LLMStore>((set) => ({
  activeProviders: ["claude", "deepseek"],
  taskRouting: {
    player_agent: "deepseek",
    economy_analysis: "openai",
    design_review: "claude",
    community_analysis: "kimi",
    social_agent: "minimax",
  },
  setActiveProviders: (providers) => set({ activeProviders: providers }),
  setTaskRoute: (task, provider) =>
    set((state) => ({
      taskRouting: { ...state.taskRouting, [task]: provider },
    })),
}));
