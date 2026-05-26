import api from "./api";

export const simulationService = {
  run: (experiment_id: string, seed = 42) =>
    api.post("/api/simulation/run", { experiment_id, seed }).then((r) => r.data),

  stop: (experiment_id: string) =>
    api.post("/api/simulation/stop", null, { params: { experiment_id } }).then((r) => r.data),

  replay: (experiment_id: string) =>
    api.post("/api/simulation/replay", null, { params: { experiment_id } }).then((r) => r.data),
};
