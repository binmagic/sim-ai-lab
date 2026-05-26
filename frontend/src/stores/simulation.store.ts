import { create } from "zustand";

export type SimulationState = "idle" | "running" | "paused" | "completed";

interface SimulationStore {
  state: SimulationState;
  currentDay: number;
  totalDays: number;
  agentCount: number;
  setState: (s: SimulationState) => void;
  setProgress: (day: number, total: number) => void;
  setAgentCount: (n: number) => void;
  reset: () => void;
}

export const useSimulationStore = create<SimulationStore>((set) => ({
  state: "idle",
  currentDay: 0,
  totalDays: 365,
  agentCount: 0,
  setState: (s) => set({ state: s }),
  setProgress: (day, total) => set({ currentDay: day, totalDays: total }),
  setAgentCount: (n) => set({ agentCount: n }),
  reset: () => set({ state: "idle", currentDay: 0, agentCount: 0 }),
}));
