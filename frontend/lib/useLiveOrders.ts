"use client";

import { useEffect, useRef, useState } from "react";
import { WS_BASE } from "./api";
import { getToken } from "./auth";
import type { LiveOrderEvent } from "./types";

const MAX_BUFFER = 25;

export function useLiveOrders() {
  const [events, setEvents] = useState<LiveOrderEvent["data"][]>([]);
  const [connected, setConnected] = useState(false);
  const socketRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    if (!getToken()) return;

    let cancelled = false;
    let retryDelay = 1000;

    function connect() {
      if (cancelled) return;
      const socket = new WebSocket(`${WS_BASE}/ws/live`);
      socketRef.current = socket;

      socket.onopen = () => {
        setConnected(true);
        retryDelay = 1000;
      };

      socket.onmessage = (event) => {
        try {
          const parsed: LiveOrderEvent = JSON.parse(event.data);
          if (parsed.type === "order.created") {
            setEvents((prev) => [parsed.data, ...prev].slice(0, MAX_BUFFER));
          }
        } catch {
          // ignore malformed frames
        }
      };

      socket.onclose = () => {
        setConnected(false);
        if (!cancelled) {
          setTimeout(connect, retryDelay);
          retryDelay = Math.min(retryDelay * 1.5, 15000);
        }
      };

      socket.onerror = () => socket.close();
    }

    connect();
    return () => {
      cancelled = true;
      socketRef.current?.close();
    };
  }, []);

  return { events, connected };
}
