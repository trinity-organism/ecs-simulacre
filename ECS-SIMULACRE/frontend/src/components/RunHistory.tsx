import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { fetchRuns, fetchRun } from "../api/client";
import type { RunDetailResponse } from "../api/types";

export default function RunHistory() {
  const [expandedRun, setExpandedRun] = useState<string | null>(null);

  const { data, isLoading } = useQuery({
    queryKey: ["runs"],
    queryFn: () => fetchRuns(50),
  });

  const { data: runDetail } = useQuery({
    queryKey: ["run", expandedRun],
    queryFn: () => fetchRun(expandedRun!),
    enabled: !!expandedRun,
  });

  if (isLoading) return <div style={{ color: "var(--text-muted)" }}>Loading runs...</div>;
  if (!data?.runs.length) return <div style={{ color: "var(--text-muted)" }}>No runs yet.</div>;

  return (
    <table className="run-table">
      <thead>
        <tr>
          <th></th>
          <th>Run ID</th>
          <th>Goal</th>
          <th>Episodes</th>
          <th>Updated</th>
        </tr>
      </thead>
      <tbody>
        {data.runs.map((run) => (
          <RunRow
            key={run.run_id}
            run={run}
            expanded={expandedRun === run.run_id}
            detail={expandedRun === run.run_id ? runDetail ?? null : null}
            onToggle={() =>
              setExpandedRun(expandedRun === run.run_id ? null : run.run_id)
            }
          />
        ))}
      </tbody>
    </table>
  );
}

interface RunRowProps {
  run: { run_id: string; goal?: string | null; episode_count: number; updated_at?: string | null };
  expanded: boolean;
  detail: RunDetailResponse | null;
  onToggle: () => void;
}

function RunRow({ run, expanded, detail, onToggle }: RunRowProps) {
  return (
    <>
      <tr>
        <td>
          <span className="run-expand" onClick={onToggle}>
            {expanded ? "▾" : "▸"}
          </span>
        </td>
        <td style={{ fontFamily: "var(--font)", fontSize: 11 }}>{run.run_id}</td>
        <td>{run.goal ?? "—"}</td>
        <td>{run.episode_count}</td>
        <td style={{ fontSize: 11, color: "var(--text-muted)" }}>
          {run.updated_at ?? "—"}
        </td>
      </tr>
      {expanded && detail && (
        <tr>
          <td colSpan={5}>
            <div className="run-episodes">
              {detail.episodes.map((ep) => (
                <div key={ep.id} className="ep">
                  <span className={`badge ${ep.status?.toLowerCase()}`}>
                    {ep.status}
                  </span>{" "}
                  <strong>{ep.concept}</strong> (depth {ep.depth}) — {ep.message}
                </div>
              ))}
              {detail.episodes.length === 0 && (
                <div style={{ color: "var(--text-muted)" }}>No episodes</div>
              )}
            </div>
          </td>
        </tr>
      )}
    </>
  );
}
