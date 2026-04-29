import { BeamsBackground } from "@/components/ui/beams-background";
import AIChatCard from "@/components/ui/ai-chat";

export default function Home() {
  return (
    <div className="relative isolate min-h-screen w-full overflow-hidden">
      <BeamsBackground
        intensity="medium"
        variant="sides"
        className="pointer-events-none absolute inset-0 z-0 min-h-screen bg-zinc-950"
      />
      <div className="relative z-10 flex min-h-screen flex-col items-center justify-center px-4 py-10">
        <AIChatCard />
      </div>
    </div>
  );
}
