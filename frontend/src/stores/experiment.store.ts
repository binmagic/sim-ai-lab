import { create } from "zustand";

export type ExperimentStatus = "pending" | "running" | "completed" | "failed";

export interface Experiment {
  id: string;
  name: string;
  version: string;
  status: ExperimentStatus;
  created_at: string;
}

interface ExperimentStore {
  experiments: Experiment[];
  current: Experiment | null;
  setExperiments: (list: Experiment[]) => void;
  setCurrent: (exp: Experiment | null) => void;
  updateStatus: (id: string, status: ExperimentStatus) => void;
}

export const useExperimentStore = create<ExperimentStore>((set) => ({
  experiments: [],
  current: null,
  setExperiments: (list) => set({ experiments: list }),
  setCurrent: (exp) => set({ current: exp }),
  updateStatus: (id, status) =>
    set((state) => ({
      experiments: state.experiments.map((e) =>
        e.id === id ? { ...e, status } : e
      ),
    })),
}));
