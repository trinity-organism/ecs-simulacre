import { useEffect, useRef } from "react";
import useWebSocket from "../hooks/useWebSocket";
import type { WSEvent } from "../api/types";

interface Props {
  seed: string;
  depth: number;
  breadth: number;
  onComplete?: (data: WSEvent) => void;
}

function formatEvent(ev: WSEvent): string {
  switch (ev.type) {
    case "started":
      return `Run ${ev.run_id} started`;
    case "cycle_start":
      return `Exploring ${ev.concept} (depth ${ev.depth})...`;
    case "cycle_complete":
      return ev.status === "SUCCESS"
        ? `${ev.concept} done (+${ev.nodes_count} nodes)`
        : `${ev.concept} failed: ${ev.error}`;
    case "completed":
      return `Run complete. ${ev.visited_count} concepts visited.`;
    case "error":
      return `Error: ${ev.error}`;
    default:
      return JSON.stringify(ev);
  }
}

export default function ExecutionMonitor({ seed, depth, breadth, onComplete }: Props) {
  const { events, connect, send, clear } = useWebSocket({ onComplete });
  const scrollRef = useRef<HTMLDivElement>(null);
  const started = useRef(false);

  useEffect(() => {
    if (started.current) return;
    started.current = true;
    clear();
    connect();
    // Short delay to ensure connection before sending
    const timer = setTimeout(() => {
      send("orchestrate", { seed, depth, breadth });
    }, 600);
    return () => clearTimeout(timer);
  }, [seed, depth, breadth, connect, send, clear]);

  useEffect(() => {
    scrollRef.current?.scrollTo(0, scrollRef.current.scrollHeight);
  }, [events]);

  return (
    <div className="execution-monitor" ref={scrollRef}>
      <strong style={{ fontSize: 12, marginBottom: 8, display: "block" }}>
        Live Execution
      </strong>
      {events.length === 0 && (
        <div className="exec-event started">Connecting...</div>
      )}
      {events.map((ev, i) => (
        <div key={i} className={`exec-event ${ev.type}`}>
          {formatEvent(ev)}
        </div>
      ))}
    </div>
  );
}
