/** Mirror of schemas.py — API request/response types. */

// ── Health ──────────────────────────────────────────────────

export interface HealthResponse {
  status: string;
  neo4j: boolean;
  qdrant: boolean;
}

// ── Intent ──────────────────────────────────────────────────

export interface IntentRequest {
  text: string;
}

export interface IntentResponse {
  objective: string;
  domain_hint: string;
  formalism: string;
  transition_mode: string;
  uncertainty_score: number;
  wwwwwhs: Record<string, string>;
  notes: string[];
}

// ── Goals ───────────────────────────────────────────────────

export interface TickRequest {
  goal: string;
  enforce_gate?: boolean;
}

export interface RunRequest {
  goal: string;
  depth?: number;
}

export interface OrchestrateRequest {
  seed: string;
  depth?: number;
  breadth?: number;
}

export interface CycleInfo {
  concept: string;
  depth: number;
  entity: number;
  status: string;
  neighbors?: string[];
  error?: string | null;
}

export interface OrchestrateResponse {
  run_id: string;
  seed: string;
  max_depth: number;
  visited_count: number;
  cycles: CycleInfo[];
}

// ── Graph ───────────────────────────────────────────────────

export interface ConceptSummary {
  id: string;
  label?: string | null;
  desc?: string | null;
  updated_at?: string | null;
}

export interface ConceptListResponse {
  concepts: ConceptSummary[];
  total: number;
}

export interface RelationInfo {
  source?: string | null;
  target?: string | null;
  relation?: string | null;
  goal?: string | null;
  run_id?: string | null;
}

export interface EpisodeInfo {
  status?: string | null;
  message?: string | null;
  timestamp?: string | null;
  depth?: number | null;
}

export interface ConceptDetailResponse {
  concept: string;
  exists: boolean;
  label?: string | null;
  desc?: string | null;
  outgoing: RelationInfo[];
  incoming: RelationInfo[];
  episodes: EpisodeInfo[];
}

export interface PathResponse {
  source: string;
  target: string;
  found: boolean;
  steps: { source: string; relation: string; target: string }[];
}

export interface GraphNode {
  id: string;
  label?: string | null;
  desc?: string | null;
}

export interface GraphEdge {
  source: string;
  target: string;
  relation: string;
}

export interface FullGraphResponse {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

// ── Runs ────────────────────────────────────────────────────

export interface RunSummary {
  run_id: string;
  goal?: string | null;
  updated_at?: string | null;
  episode_count: number;
}

export interface RunListResponse {
  runs: RunSummary[];
}

export interface RunEpisode {
  id: string;
  concept?: string | null;
  depth?: number | null;
  status?: string | null;
  message?: string | null;
  timestamp?: string | null;
}

export interface RunDetailResponse {
  run_id: string;
  goal?: string | null;
  updated_at?: string | null;
  episodes: RunEpisode[];
}

// ── WebSocket ───────────────────────────────────────────────

export interface WSEvent {
  type: string;
  run_id?: string | null;
  concept?: string | null;
  depth?: number | null;
  status?: string | null;
  nodes_count?: number | null;
  visited_count?: number | null;
  error?: string | null;
}
