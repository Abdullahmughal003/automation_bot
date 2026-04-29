import fs from "node:fs";

/**
 * Loads Google credential JSON from env.
 * Priority: GOOGLE_SERVICE_ACCOUNT_JSON → GOOGLE_APPLICATION_CREDENTIALS (file path).
 */
export function loadGoogleCredentials() {
  const inline = process.env.GOOGLE_SERVICE_ACCOUNT_JSON?.trim();
  if (inline) {
    return JSON.parse(inline);
  }
  const filepath = process.env.GOOGLE_APPLICATION_CREDENTIALS?.trim();
  if (!filepath) {
    throw new Error(
      "No credentials: either set OAuth (GOOGLE_CLIENT_ID + GOOGLE_CLIENT_SECRET + GOOGLE_OAUTH_REFRESH_TOKEN) or service account (GOOGLE_SERVICE_ACCOUNT_JSON / GOOGLE_APPLICATION_CREDENTIALS)."
    );
  }
  const raw = fs.readFileSync(filepath, "utf8");
  return JSON.parse(raw);
}
