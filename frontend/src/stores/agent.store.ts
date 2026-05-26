import { create } from "zustand";

export interface AgentTemplate {
  id: string;
  archetype: string;
  monthly_budget: number;
  profile: Record<string, number>;
}

interface AgentStore {
  templates: AgentTemplate[];
  setTemplates: (list: AgentTemplate[]) => void;
  upsertTemplate: (t: AgentTemplate) => void;
}

export const useAgentStore = create<AgentStore>((set) => ({
  templates: [],
  setTemplates: (list) => set({ templates: list }),
  upsertTemplate: (t) =>
    set((state) => {
      const exists = state.templates.find((x) => x.id === t.id);
      return {
        templates: exists
          ? state.templates.map((x) => (x.id === t.id ? t : x))
          : [...state.templates, t],
      };
    }),
}));
