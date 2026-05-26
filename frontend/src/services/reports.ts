import api from "./api";
import type { Report } from "@/stores/report.store";

export const reportsService = {
  list: (): Promise<Report[]> =>
    api.get("/api/reports").then((r) => r.data),

  get: (id: string): Promise<Report> =>
    api.get(`/api/reports/${id}`).then((r) => r.data),
};
