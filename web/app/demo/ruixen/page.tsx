"use client";

import Link from "next/link";
import RuixenMoonChat from "@/components/ui/ruixen-moon-chat";

export default function RuixenMoonDemoPage() {
  return (
    <main className="min-h-screen w-full bg-black text-white">
      <nav className="sticky top-0 z-50 border-b border-neutral-800 bg-black/80 px-4 py-3 backdrop-blur">
        <Link
          href="/demo"
          className="text-sm text-sky-400 underline underline-offset-2 hover:text-sky-300"
        >
          ← Animation demo (scripted chat)
        </Link>
        <Link
          href="/"
          className="ml-4 text-sm text-neutral-400 underline-offset-2 hover:text-white"
        >
          Live advisor
        </Link>
      </nav>

      <section className="flex w-full items-start justify-center">
        <RuixenMoonChat />
      </section>

      <footer className="border-t border-neutral-800 py-4 text-center text-sm text-neutral-500">
        © {new Date().getFullYear()} Ruixen Demo Page
      </footer>
    </main>
  );
}
