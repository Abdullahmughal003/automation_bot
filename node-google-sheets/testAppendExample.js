import dotenv from "dotenv";

import { writeLeadToSheet } from "./sheetLeadWriter.js";

dotenv.config();

await writeLeadToSheet({
  name: "Example User",
  email: "example@example.com",
  company: "Acme Inc",
  industry: "SaaS",
  revenueStage: "$2M-$10M",
  problemPattern: "Tool Sprawl",
  urgency: "this quarter",
  routingPath: "A",
  conversationSummary: "Demo row from testAppendExample.js",
  transcript: "user: hi\nassistant: hello",
  decisionAuthorityIndicator: true,
});

console.log("Appended sample lead.");
