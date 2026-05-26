import { create } from "zustand";

export interface Report {
  id: string;
  experiment_id: string;
  type: "economy" | "revenue" | "retention" | "lifecycle" | "activity";
  format: "markdown" | "html" | "pdf";
  url: string;
  created_at: string;
}

interface ReportStore {
  reports: Report[];
  setReports: (list: Report[]) => void;
  addReport: (r: Report) => void;
}

export const useReportStore = create<ReportStore>((set) => ({
  reports: [],
  setReports: (list) => set({ reports: list }),
  addReport: (r) => set((state) => ({ reports: [r, ...state.reports] })),
}));
