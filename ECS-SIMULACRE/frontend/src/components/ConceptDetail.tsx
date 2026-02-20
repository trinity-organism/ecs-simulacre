import { useQuery } from "@tanstack/react-query";
import { fetchConcept } from "../api/client";

interface Props {
  conceptId: string | null;
}

export default function ConceptDetail({ conceptId }: Props) {
  const { data, isLoading, error } = useQuery({
    queryKey: ["concept", conceptId],
    queryFn: () => fetchConcept(conceptId!),
    enabled: !!conceptId,
  });

  if (!conceptId) {
    return (
      <div className="concept-panel">
        <p style={{ color: "var(--text-muted)", fontSize: 12 }}>
          Click a node to see details
        </p>
      </div>
    );
  }

  if (isLoading) return <div className="concept-panel">Loading...</div>;
  if (error) return <div className="concept-panel error-text">Error loading concept</div>;
  if (!data) return null;

  return (
    <div className="concept-panel">
      <h3>{data.label ?? data.concept}</h3>
      {data.desc && <p style={{ fontSize: 12, marginBottom: 12 }}>{data.desc}</p>}

      {data.outgoing.length > 0 && (
        <div className="section">
          <h4>Outgoing Relations</h4>
          {data.outgoing.map((r, i) => (
            <div key={i} className="relation-item">
              {r.relation} → {r.target}
            </div>
          ))}
        </div>
      )}

      {data.incoming.length > 0 && (
        <div className="section">
          <h4>Incoming Relations</h4>
          {data.incoming.map((r, i) => (
            <div key={i} className="relation-item">
              {r.source} → {r.relation}
            </div>
          ))}
        </div>
      )}

      {data.episodes.length > 0 && (
        <div className="section">
          <h4>Episodes</h4>
          {data.episodes.map((ep, i) => (
            <div key={i} className="episode-item">
              <span className={`badge ${ep.status?.toLowerCase()}`}>
                {ep.status}
              </span>{" "}
              depth {ep.depth} — {ep.message}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
