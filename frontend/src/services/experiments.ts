import api from "./api";
import type { Experiment } from "@/stores/experiment.store";

export const experimentsService = {
  list: (): Promise<Experiment[]> =>
    api.get("/api/experiments").then((r) => r.data),

  get: (id: string): Promise<Experiment> =>
    api.get(`/api/experiments/${id}`).then((r) => r.data),

  create: (payload: { name: string; version: string; config_path: string }) =>
    api.post("/api/experiments", payload).then((r) => r.data),

  delete: (id: string) =>
    api.delete(`/api/experiments/${id}`).then((r) => r.data),
};
