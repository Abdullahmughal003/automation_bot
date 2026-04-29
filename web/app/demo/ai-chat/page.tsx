import { BeamsBackground } from "@/components/ui/beams-background";
import AIChatCard from "@/components/ui/ai-chat";
import Link from "next/link";

export default function AIChatDemoPage() {
  return (
    <div className="relative isolate min-h-screen w-full overflow-hidden">
      <BeamsBackground
        intensity="medium"
        variant="sides"
        className="pointer-events-none absolute inset-0 z-0 min-h-screen bg-zinc-950"
      />
      <div className="relative z-10 flex min-h-screen flex-col items-center justify-center px-4 py-10">
        <nav className="mb-6 text-center">
          <Link
            href="/demo"
            className="text-sm text-sky-400 underline underline-offset-2 hover:text-sky-300"
          >
            ← Scripted animation demo
          </Link>
          <Link
            href="/advisor"
            className="ml-4 text-sm text-zinc-400 underline-offset-2 hover:text-white hover:underline"
          >
            Full chat UI (legacy layout)
          </Link>
          <Link
            href="/demo/beams"
            className="ml-4 text-sm text-emerald-400/90 underline underline-offset-2 hover:text-emerald-300"
          >
            Beams-only demo →
          </Link>
        </nav>
        <AIChatCard />
      </div>
    </div>
  );
}
