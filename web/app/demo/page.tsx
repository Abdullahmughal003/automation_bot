"use client";

import ChatComponent from "@/components/ui/chat-interface";
import type { ChatConfig, UiConfig } from "@/components/ui/chat-interface";
import Link from "next/link";

/** Scripted showcase (motion + loaders). */
export default function DemoOne() {
  const uiConfig: UiConfig = {
    containerWidth: 550,
    containerHeight: 450,
    backgroundColor: "#F5EBE0",
    autoRestart: true,
    restartDelay: 3000,
    loader: { dotColor: "#936639" },
    linkBubbles: {
      backgroundColor: "#F5EBE0",
      textColor: "#936639",
      iconColor: "#936639",
      borderColor: "#F5EBE0",
    },
    leftChat: {
      backgroundColor: "#FDF6EE",
      textColor: "#582F0E",
      borderColor: "#E3D5CA",
      showBorder: true,
      nameColor: "#936639",
    },
    rightChat: {
      backgroundColor: "#EDE0D4",
      textColor: "#582F0E",
      borderColor: "#d1d1d1",
      showBorder: false,
      nameColor: "#936639",
    },
  };

  const chatConfig: ChatConfig = {
    leftPerson: {
      name: "Tony",
      avatar:
        "https://res.cloudinary.com/dctgknnt7/image/upload/v1758823069/10_qujlpy.jpg",
    },
    rightPerson: {
      name: "Brendon",
      avatar:
        "https://res.cloudinary.com/dctgknnt7/image/upload/v1758731402/2_hme6yu.jpg",
    },
    messages: [
      {
        id: 1,
        sender: "left",
        type: "text",
        content: "Hey! Did you see the latest project updates?",
        maxWidth: "max-w-sm",
        loader: { enabled: true, delay: 1000, duration: 2000 },
      },
      {
        id: 2,
        sender: "right",
        type: "text",
        content: "Not yet! What's new?",
        loader: { enabled: true, delay: 4000, duration: 1500 },
      },
      {
        id: 3,
        sender: "left",
        type: "text-with-links",
        content: "We're on track to complete it by the end of the quarter.",
        maxWidth: "max-w-xs",
        links: [{ text: "Substack" }, { text: "Youtube" }],
        loader: { enabled: true, delay: 6000, duration: 1800 },
      },
      {
        id: 4,
        sender: "left",
        type: "image",
        content:
          "https://res.cloudinary.com/dctgknnt7/image/upload/v1758636253/cld-sample.jpg",
        loader: { enabled: false, delay: 10500, duration: 2000 },
      },
      {
        id: 5,
        sender: "right",
        type: "text",
        content: "These look great! Thanks for sharing.",
        loader: { enabled: true, delay: 8500, duration: 1200 },
      },
    ],
  };

  return (
    <div className="min-h-screen bg-zinc-100 py-12">
      <div className="mb-8 flex flex-wrap items-center justify-center gap-4 text-center">
        <Link href="/" className="text-sm text-sky-700 underline underline-offset-2">
          ← Home — advisor chat card
        </Link>
        <Link href="/advisor" className="text-sm text-sky-700 underline underline-offset-2">
          Full-screen chat UI
        </Link>
        <Link
          href="/demo/ai-chat"
          className="text-sm text-emerald-800 underline underline-offset-2"
        >
          Compact card demo →
        </Link>
        <Link
          href="/demo/ruixen"
          className="text-sm text-violet-700 underline underline-offset-2"
        >
          Ruixen moon shell →
        </Link>
        <Link
          href="/demo/beams"
          className="text-sm text-cyan-800 underline underline-offset-2"
        >
          Beams background demo →
        </Link>
      </div>
      <ChatComponent config={chatConfig} uiConfig={uiConfig} />
    </div>
  );
}
