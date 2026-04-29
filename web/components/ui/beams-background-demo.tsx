import { BeamsBackground } from "@/components/ui/beams-background";

/** Standalone beams preview (marketing-style title). For chat, use beams behind `AIChatCard` only. */
export function BeamsBackgroundDemo() {
  return (
    <BeamsBackground intensity="medium" variant="full" className="min-h-screen w-full">
      <div className="flex flex-col items-center gap-6 py-20 text-center">
        <h1 className="text-4xl font-semibold tracking-tight text-white md:text-6xl">
          Beams
          <br />
          Background
        </h1>
        <p className="max-w-lg text-lg text-white/70">
          Integrated as flank lighting beside the advisory chat card.
        </p>
      </div>
    </BeamsBackground>
  );
}
