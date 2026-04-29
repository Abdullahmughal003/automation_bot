"use client";

import { useState, useCallback, useEffect, useRef } from "react";
import { motion } from "motion/react";
import { cn } from "@/lib/utils";

/** Same session key as `riverstone-advisor-chat.tsx` — continues conversations consistently. */
const SESSION_KEY = "riverstone_session_id";

/** Canonical opening line aligned with existing advisor UX. */
const WELCOME =
  "Hello. I'm the Riverstone lead advisor. I help founders navigate technical bottlenecks and scaling challenges. How can I help you today?";

/** Display title — matches advisory product naming (Advisor persona in structured state). */
const BOT_DISPLAY_NAME = "Riverstone Advisor";

export default function AIChatCard({ className }: { className?: string }) {
  const sessionIdRef = useRef("");
  const bottomRef = useRef<HTMLDivElement>(null);
  const [messages, setMessages] = useState<
    { sender: "ai" | "user"; text: string }[]
  >([{ sender: "ai", text: WELCOME }]);
  const [input, setInput] = useState("");
  const [isTyping, setIsTyping] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const ensureSession = useCallback(() => {
    try {
      let sid = sessionStorage.getItem(SESSION_KEY);
      if (!sid) {
        sid = `session_${Math.random().toString(36).slice(2, 11)}`;
        sessionStorage.setItem(SESSION_KEY, sid);
      }
      sessionIdRef.current = sid;
    } catch {
      sessionIdRef.current = `session_${Math.random().toString(36).slice(2, 11)}`;
    }
  }, []);

  useEffect(() => {
    ensureSession();
  }, [ensureSession]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isTyping]);

  const handleSend = async () => {
    const trimmed = input.trim();
    if (!trimmed || isTyping) return;
    ensureSession();
    setMessages((prev) => [...prev, { sender: "user", text: trimmed }]);
    setInput("");
    setError(null);
    setIsTyping(true);

    try {
      const res = await fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: trimmed,
          session_id: sessionIdRef.current || "session_fallback",
        }),
      });
      if (!res.ok) {
        const errBody = (await res.json().catch(() => ({}))) as {
          detail?: string;
        };
        throw new Error(errBody.detail || `HTTP ${res.status}`);
      }
      const data = (await res.json()) as { response: string };
      setMessages((prev) => [...prev, { sender: "ai", text: data.response }]);
    } catch (e) {
      const msg = e instanceof Error ? e.message : "Request failed";
      setError(msg);
      setMessages((prev) => [
        ...prev,
        {
          sender: "ai",
          text: "Unable to reach the advisory service right now. Confirm the API is running and BACKEND_URL is set for this app.",
        },
      ]);
    } finally {
      setIsTyping(false);
    }
  };

  return (
    <div
      className={cn(
        "relative flex h-[min(560px,calc(100vh-4rem))] w-full max-w-[400px] flex-col overflow-hidden rounded-2xl border border-white/12 bg-black/90 shadow-2xl backdrop-blur-xl",
        className
      )}
    >
      <div
        className="pointer-events-none absolute inset-0 rounded-2xl bg-gradient-to-br from-zinc-900/95 via-black to-zinc-950"
        aria-hidden
      />

      <header className="relative z-10 border-b border-white/10 px-4 py-3">
        <h2 className="text-base font-semibold tracking-tight text-white">
          {BOT_DISPLAY_NAME}
        </h2>
        <p className="text-xs text-zinc-400">Fractional CTO advisory</p>
      </header>

      {error ? (
        <p className="relative z-10 border-b border-red-900/40 bg-red-950/40 px-4 py-2 text-xs text-red-200">
          {error}
        </p>
      ) : null}

      <div className="relative z-10 flex flex-1 flex-col overflow-hidden">
        <div className="flex-1 space-y-3 overflow-y-auto px-4 py-3 text-sm">
          {messages.map((msg, i) => (
            <motion.div
              key={`${i}-${msg.text.slice(0, 24)}`}
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.25 }}
              className={cn(
                "max-w-[88%] rounded-xl px-3 py-2.5 shadow-sm",
                msg.sender === "ai"
                  ? "self-start bg-white/10 text-zinc-100"
                  : "self-end bg-zinc-600/90 font-medium text-white"
              )}
            >
              {msg.text}
            </motion.div>
          ))}

          {isTyping ? (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="self-start rounded-xl bg-white/8 px-3 py-2 text-xs text-zinc-400"
            >
              …
            </motion.div>
          ) : null}
          <div ref={bottomRef} />
        </div>

        <div className="relative z-10 flex items-stretch gap-2 border-t border-white/10 p-3">
          <input
            type="text"
            className="min-h-10 flex-1 rounded-lg border border-white/10 bg-black/50 px-3 py-2 text-sm text-white placeholder:text-zinc-500 focus:outline-none focus:ring-1 focus:ring-white/30"
            placeholder="Type a message…"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                void handleSend();
              }
            }}
            autoComplete="off"
            disabled={isTyping}
            aria-label="Message"
          />
          <button
            type="button"
            onClick={() => void handleSend()}
            disabled={isTyping || !input.trim()}
            className="shrink-0 rounded-lg border border-white/15 bg-white/10 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-white/15 disabled:cursor-not-allowed disabled:opacity-40"
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
}
