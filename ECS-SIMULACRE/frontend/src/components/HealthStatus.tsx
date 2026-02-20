import { useQuery } from "@tanstack/react-query";
import { fetchHealth } from "../api/client";

export default function HealthStatus() {
  const { data, isLoading } = useQuery({
    queryKey: ["health"],
    queryFn: fetchHealth,
    refetchInterval: 15_000,
  });

  const dotClass = (ok?: boolean) =>
    isLoading ? "dot loading" : ok ? "dot up" : "dot down";

  return (
    <div className="health-dots">
      <span className="health-dot">
        <span className={dotClass(data?.neo4j)} />
        Neo4j
      </span>
      <span className="health-dot">
        <span className={dotClass(data?.qdrant)} />
        Qdrant
      </span>
    </div>
  );
}
