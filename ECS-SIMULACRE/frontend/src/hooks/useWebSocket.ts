import { useCallback, useEffect, useRef, useState } from "react";
import type { WSEvent } from "../api/types";

interface UseWSOptions {
  onEvent?: (event: WSEvent) => void;
  onComplete?: (event: WSEvent) => void;
}

export default function useWebSocket(opts: UseWSOptions = {}) {
  const wsRef = useRef<WebSocket | null>(null);
  const [connected, setConnected] = useState(false);
  const [events, setEvents] = useState<WSEvent[]>([]);

  useEffect(() => {
    return () => {
      wsRef.current?.close();
    };
  }, []);

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return;

    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const ws = new WebSocket(`${protocol}//${window.location.host}/api/ws/execution`);

    ws.onopen = () => setConnected(true);
    ws.onclose = () => setConnected(false);
    ws.onmessage = (msg) => {
      try {
        const event: WSEvent = JSON.parse(msg.data);
        setEvents((prev) => [...prev, event]);
        opts.onEvent?.(event);
        if (event.type === "completed" || event.type === "error") {
          opts.onComplete?.(event);
        }
      } catch {
        // ignore malformed messages
      }
    };

    wsRef.current = ws;
  }, [opts]);

  const send = useCallback(
    (action: string, payload: Record<string, unknown>) => {
      if (wsRef.current?.readyState !== WebSocket.OPEN) {
        connect();
        // Wait a bit for connection
        setTimeout(() => {
          wsRef.current?.send(JSON.stringify({ action, ...payload }));
        }, 500);
      } else {
        wsRef.current.send(JSON.stringify({ action, ...payload }));
      }
    },
    [connect],
  );

  const clear = useCallback(() => setEvents([]), []);

  return { connected, events, connect, send, clear };
}
