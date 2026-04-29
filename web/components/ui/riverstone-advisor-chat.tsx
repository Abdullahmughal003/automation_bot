"use client";

import ChatComponent from "@/components/ui/chat-interface";
import type {
  ChatConfig,
  Message,
  Person,
  UiConfig,
} from "@/components/ui/chat-interface";
import { useCallback, useEffect, useRef, useState } from "react";

const SESSION_KEY = "riverstone_session_id";

const WELCOME_MESSAGE =
  "Hello. I'm the Riverstone lead advisor. I help founders navigate technical bottlenecks and scaling challenges. How can I help you today?";

/** Dark theme styling — live advisor page. */
export const DEMO_STYLE_UI_CONFIG: UiConfig = {
  containerWidth: 550,
  containerHeight: 520,
  backgroundColor: "#0f1117",
  autoRestart: false,
  loader: { dotColor: "#7dd3fc" },
  linkBubbles: {
    backgroundColor: "#27272a",
    textColor: "#a5b4fc",
    iconColor: "#818cf8",
    borderColor: "#3f3f46",
  },
  leftChat: {
    backgroundColor: "#1e293b",
    textColor: "#e2e8f0",
    borderColor: "#334155",
    showBorder: true,
    nameColor: "#93c5fd",
  },
  rightChat: {
    backgroundColor: "#292524",
    textColor: "#fafaf9",
    borderColor: "#44403c",
    showBorder: false,
    nameColor: "#d6d3d1",
  },
};

const ADVISOR: Person = {
  name: "Advisor",
  avatar:
    "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=128&h=128&fit=crop&crop=faces",
};

const FOUNDER: Person = {
  name: "You",
  avatar:
    "https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=128&h=128&fit=crop&crop=faces",
};

function instant(message: Omit<Message, "loader"> & Partial<Pick<Message, "loader">>): Message {
  return {
    ...message,
    loader: { enabled: false, ...(message.loader || {}) },
  };
}

export default function RiverstoneAdvisorChat() {
  const nextIdRef = useRef(2);
  const [chatKey, setChatKey] = useState(0);
  const sessionIdRef = useRef("");
  const [draft, setDraft] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [messages, setMessages] = useState<Message[]>([
    instant({
      id: 1,
      sender: "left",
      type: "text",
      content: WELCOME_MESSAGE,
      maxWidth: "max-w-sm",
    }),
  ]);

  const ensureSessionId = useCallback(() => {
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
    ensureSessionId();
  }, [ensureSessionId]);

  type ChatWorkflow = {
    routing_path: string;
    clarity_call_booking_url?: string | null;
    mocked_founder_webhook?: boolean;
    mocked_nurture_sequence?: boolean;
    sheet_logged?: boolean;
  };

  const [lastWorkflow, setLastWorkflow] = useState<ChatWorkflow | null>(null);

  const resetChat = useCallback(() => {
    try {
      const sid = `session_${Math.random().toString(36).slice(2, 11)}`;
      sessionStorage.setItem(SESSION_KEY, sid);
      sessionIdRef.current = sid;
    } catch {
      sessionIdRef.current = `session_${Math.random().toString(36).slice(2, 11)}`;
    }
    nextIdRef.current = 2;
    setDraft("");
    setError(null);
    setLoading(false);
    setLastWorkflow(null);
    setMessages([
      instant({
        id: 1,
        sender: "left",
        type: "text",
        content: WELCOME_MESSAGE,
        maxWidth: "max-w-sm",
      }),
    ]);
    setChatKey((k) => k + 1);
  }, []);

  const submit = useCallback(async () => {
    const trimmed = draft.trim();
    if (!trimmed || loading) return;
    ensureSessionId();

    const userId = nextIdRef.current++;
    const userMsg = instant({
      id: userId,
      sender: "right",
      type: "text",
      content: trimmed,
      maxWidth: "max-w-md",
    });
    setMessages((prev) => [...prev, userMsg]);
    setDraft("");
    setError(null);
    setLoading(true);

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

      const data = (await res.json()) as {
        response: string;
        workflow?: ChatWorkflow | null;
      };

      const aid = nextIdRef.current++;
      const assistantMsg = instant({
        id: aid,
        sender: "left",
        type: "text",
        content: data.response,
        maxWidth: "max-w-md",
      });
      setMessages((prev) => [...prev, assistantMsg]);
      setLastWorkflow(data.workflow ?? null);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Request failed");
    } finally {
      setLoading(false);
    }
  }, [draft, loading, ensureSessionId]);

  const chatConfig: ChatConfig = {
    leftPerson: ADVISOR,
    rightPerson: FOUNDER,
    messages,
  };

  return (
    <div className="flex min-h-screen flex-col bg-zinc-950">
      <header className="sticky top-0 z-20 border-b border-zinc-800 bg-zinc-950/90 px-4 py-3 shadow-sm backdrop-blur">
        <div className="mx-auto flex max-w-xl flex-wrap items-center">
          <h1 className="text-lg font-semibold tracking-tight text-zinc-100">
            Riverstone lead advisor
          </h1>
        </div>
      </header>

      <main className="flex flex-1 flex-col items-center px-4 pb-40 pt-10">
        {error ? (
          <div className="mb-4 w-full max-w-xl rounded-md border border-red-900/60 bg-red-950/50 px-3 py-2 text-sm text-red-200">
            {error}
            <span className="mt-1 block text-xs text-red-300/90">
              Ensure the API is running and{" "}
              <code className="rounded bg-red-950/80 px-1 text-red-100">BACKEND_URL</code> in{" "}
              <code className="rounded bg-red-950/80 px-1 text-red-100">web/.env.local</code>{" "}
              matches your FastAPI port.
            </span>
          </div>
        ) : null}

        {lastWorkflow ? (
          <div className="mb-4 w-full max-w-xl space-y-3">
            {lastWorkflow.routing_path === "A" &&
            lastWorkflow.clarity_call_booking_url ? (
              <div className="rounded-xl border border-sky-900/80 bg-sky-950/40 px-4 py-4 text-sm text-sky-50 shadow-sm backdrop-blur">
                <div className="mb-2 font-semibold text-sky-100">
                  Book your Clarity Call (Microsoft Bookings)
                </div>
                <p className="mb-3 text-xs text-sky-200/90">
                  You&apos;re routed for a synchronous strategy session—instrumentation flagged this as a qualified path.
                  {lastWorkflow.mocked_founder_webhook ? (
                    <span className="mt-2 block rounded bg-sky-900/60 px-2 py-1 text-[11px] text-sky-100/90">
                      (Mocked) Founder webhook dispatched for Path A routing.
                    </span>
                  ) : null}
                </p>
                <a
                  href={lastWorkflow.clarity_call_booking_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex rounded-lg bg-sky-600 px-4 py-2.5 text-sm font-medium text-white shadow hover:bg-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-400"
                >
                  Open Clarity Call booking →
                </a>
              </div>
            ) : null}

            {lastWorkflow.routing_path === "B" ? (
              <div className="rounded-xl border border-amber-900/70 bg-amber-950/30 px-4 py-4 text-sm text-amber-100">
                <div className="mb-2 font-semibold text-amber-50">Nurture track</div>
                <p className="text-xs text-amber-200/90">
                  {lastWorkflow.mocked_nurture_sequence
                    ? "(Mocked) Drip nurture sequence queued for this founder."
                    : "Continuing nurture engagement—timing or scope suggests a paced follow-up cadence instead of forcing a call immediately."}
                </p>
              </div>
            ) : null}

            {lastWorkflow.routing_path === "C" ? (
              <div className="rounded-lg border border-zinc-800 bg-zinc-900/60 px-3 py-2 text-xs text-zinc-400">
                Path C — disqualified for immediate book-a-call; lead still logged for traceability.
              </div>
            ) : null}

            {lastWorkflow.sheet_logged ? (
              <div className="text-center text-[11px] text-zinc-500">
                Full lead logged to Sheets (Riverstone workbook).
              </div>
            ) : null}
          </div>
        ) : null}

        <div className="w-full max-w-xl">
          <ChatComponent
            key={chatKey}
            config={chatConfig}
            uiConfig={DEMO_STYLE_UI_CONFIG}
            isThinking={loading}
          />
        </div>

        <form
          className="fixed inset-x-0 bottom-0 z-30 border-t border-zinc-800 bg-zinc-950/95 px-4 py-4 backdrop-blur"
          onSubmit={(e) => {
            e.preventDefault();
            void submit();
          }}
        >
          <div className="mx-auto flex w-full max-w-xl flex-col gap-2 sm:flex-row sm:items-center">
            <input
              className="min-h-11 flex-1 rounded-lg border border-zinc-700 bg-zinc-900 px-4 py-2.5 text-sm text-zinc-100 shadow-sm placeholder:text-zinc-500 focus:border-sky-500 focus:outline-none focus:ring-1 focus:ring-sky-500"
              placeholder="Type your message…"
              value={draft}
              onChange={(e) => setDraft(e.target.value)}
              disabled={loading}
              autoComplete="off"
            />
            <div className="flex gap-2">
              <button
                type="button"
                onClick={resetChat}
                disabled={loading}
                className="min-h-11 shrink-0 rounded-lg border border-zinc-600 bg-zinc-900 px-4 py-2.5 text-sm font-medium text-zinc-100 hover:bg-zinc-800 disabled:opacity-50"
              >
                Restart
              </button>
              <button
                type="submit"
                disabled={loading || !draft.trim()}
                className="min-h-11 shrink-0 rounded-lg bg-sky-600 px-5 py-2.5 text-sm font-medium text-white shadow-sm hover:bg-sky-500 disabled:cursor-not-allowed disabled:opacity-50"
              >
                Send
              </button>
            </div>
          </div>
        </form>
      </main>
    </div>
  );
}
