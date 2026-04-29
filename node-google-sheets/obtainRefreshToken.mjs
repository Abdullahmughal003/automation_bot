#!/usr/bin/env node
/**
 * One-time helper: OAuth user consent → refresh_token for unattended Sheets access.
 *
 * 1. In Google Cloud, OAuth Client type "Web application", add Authorized redirect URIs exactly:
 *    http://localhost:3000/oauth2callback  (must match GOOGLE_OAUTH_REDIRECT_URI below)
 * 2. Add your Gmail as a Test user on the OAuth consent screen.
 * 3. npm install && node obtainRefreshToken.mjs
 * 4. Open the printed URL, approve, paste the redirected URL OR the "?code=" value.
 * 5. Put GOOGLE_OAUTH_REFRESH_TOKEN in .env (and never commit).
 */

import { OAuth2Client } from "google-auth-library";
import dotenv from "dotenv";
import readline from "node:readline/promises";
import { stdin as input, stdout as output } from "node:process";

dotenv.config();

const REDIRECT =
  process.env.GOOGLE_OAUTH_REDIRECT_URI?.trim() ||
  "http://localhost:3000/oauth2callback";
const CLIENT_ID = process.env.GOOGLE_CLIENT_ID?.trim();
const CLIENT_SECRET = process.env.GOOGLE_CLIENT_SECRET?.trim();

if (!CLIENT_ID || !CLIENT_SECRET) {
  console.error(
    "Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET in .env before running."
  );
  process.exit(1);
}

const SCOPES = ["https://www.googleapis.com/auth/spreadsheets"];

const client = new OAuth2Client(CLIENT_ID, CLIENT_SECRET, REDIRECT);
const authUrl = client.generateAuthUrl({
  access_type: "offline",
  prompt: "consent",
  scope: SCOPES,
});

console.log("\n1) Confirm this Authorized redirect URI is in Google Cloud (exact match):\n");
console.log("   ", REDIRECT);
console.log("\n2) Open this URL in your browser:\n\n", authUrl, "\n");
console.log(
  '3) After approving, paste the FULL redirect URL (starts with "' +
    REDIRECT.split("/").slice(0, 3).join("/") +
    '...") OR paste only the "?code=..." parameter value.\n'
);

const rl = readline.createInterface({ input, output });
const pasted = await rl.question("Paste here: ");
await rl.close();

let code = pasted.trim();

const codeMatch = code.match(/[?&]code=([^&]+)/);
if (codeMatch) {
  code = decodeURIComponent(codeMatch[1]);
}

try {
  const { tokens } = await client.getToken(code.replace(/^code=/i, ""));
  if (!tokens.refresh_token) {
    console.warn(
      "No refresh_token returned. Revoke app access once in Google Account → Security → Third-party apps, then run again with prompt consent (this script sets prompt=consent)."
    );
    console.log("tokens:", tokens);
    process.exit(1);
  }
  console.log("\n— Add these to .env —\n");
  console.log("GOOGLE_OAUTH_REDIRECT_URI=" + REDIRECT);
  console.log("GOOGLE_OAUTH_REFRESH_TOKEN=" + tokens.refresh_token + "\n");
} catch (e) {
  console.error("Exchange failed:", e.message);
  process.exit(1);
}
