/** Thin fetch wrapper for the ECS-SIMULACRE API. */

import type {
  ConceptDetailResponse,
  ConceptListResponse,
  FullGraphResponse,
  HealthResponse,
  IntentResponse,
  OrchestrateResponse,
  RunDetailResponse,
  RunListResponse,
} from "./types";

const BASE = "/api";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail ?? `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

// ── Health ──────────────────────────────────────────────────

export const fetchHealth = () => request<HealthResponse>("/health");

// ── Intent ──────────────────────────────────────────────────

export const translateIntent = (text: string) =>
  request<IntentResponse>("/intent/translate", {
    method: "POST",
    body: JSON.stringify({ text }),
  });

// ── Goals ───────────────────────────────────────────────────

export const tickGoal = (goal: string, enforce_gate = true) =>
  request<Record<string, unknown>>("/goals/tick", {
    method: "POST",
    body: JSON.stringify({ goal, enforce_gate }),
  });

export const runGoal = (goal: string, depth = 1) =>
  request<Record<string, unknown>>("/goals/run", {
    method: "POST",
    body: JSON.stringify({ goal, depth }),
  });

export const orchestrate = (seed: string, depth = 2, breadth = 6) =>
  request<OrchestrateResponse>("/goals/orchestrate", {
    method: "POST",
    body: JSON.stringify({ seed, depth, breadth }),
  });

// ── Graph ───────────────────────────────────────────────────

export const fetchConcepts = (limit = 50, offset = 0) =>
  request<ConceptListResponse>(`/graph/concepts?limit=${limit}&offset=${offset}`);

export const fetchConcept = (id: string) =>
  request<ConceptDetailResponse>(`/graph/concept/${encodeURIComponent(id)}`);

export const fetchPath = (source: string, target: string, maxHops = 4) =>
  request<unknown>(
    `/graph/path?source=${encodeURIComponent(source)}&target=${encodeURIComponent(target)}&max_hops=${maxHops}`
  );

export const fetchFullGraph = (limit = 200) =>
  request<FullGraphResponse>(`/graph/full?limit=${limit}`);

// ── Runs ────────────────────────────────────────────────────

export const fetchRuns = (limit = 20) =>
  request<RunListResponse>(`/runs?limit=${limit}`);

export const fetchRun = (runId: string) =>
  request<RunDetailResponse>(`/runs/${encodeURIComponent(runId)}`);
