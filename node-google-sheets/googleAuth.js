/**
 * Resolves Google auth for Sheets: OAuth2 (user consent) OR service account (recommended for bots).
 *
 * OAuth path (this file):
 *   GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_OAUTH_REFRESH_TOKEN
 *   GOOGLE_OAUTH_REDIRECT_URI must match the URI used when the refresh token was issued
 *
 * Service account path:
 *   GOOGLE_SERVICE_ACCOUNT_JSON or GOOGLE_APPLICATION_CREDENTIALS
 */

import { JWT, OAuth2Client } from "google-auth-library";

import { loadGoogleCredentials } from "./credentialLoader.js";

const SHEET_SCOPES = ["https://www.googleapis.com/auth/spreadsheets"];

function jwtClientFromCreds(creds) {
  const key =
    typeof creds.private_key === "string"
      ? creds.private_key.replace(/\\n/g, "\n")
      : creds.private_key;

  return new JWT({
    email: creds.client_email,
    key,
    scopes: SHEET_SCOPES,
    subject: process.env.GOOGLE_SHEETS_DELEGATED_USER_EMAIL || undefined,
  });
}

/**
 * @returns {Promise<import("google-auth-library").AnyAuthClient>}
 */
export async function getSheetsAuth() {
  const clientId = process.env.GOOGLE_CLIENT_ID?.trim();
  const clientSecret = process.env.GOOGLE_CLIENT_SECRET?.trim();
  const refreshToken = process.env.GOOGLE_OAUTH_REFRESH_TOKEN?.trim();
  const redirectUri =
    process.env.GOOGLE_OAUTH_REDIRECT_URI?.trim() ||
    "http://localhost:3000/oauth2callback";

  if (clientId && clientSecret && refreshToken) {
    const oauth2 = new OAuth2Client(clientId, clientSecret, redirectUri);
    oauth2.setCredentials({ refresh_token: refreshToken });
    await oauth2.getAccessToken();
    return oauth2;
  }

  if (clientId || clientSecret) {
    throw new Error(
      "GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET are set but GOOGLE_OAUTH_REFRESH_TOKEN is missing. " +
        "Run: node obtainRefreshToken.mjs (once), then paste the refresh token into .env."
    );
  }

  const creds = loadGoogleCredentials();
  const jwt = jwtClientFromCreds(creds);
  await jwt.authorize();
  return jwt;
}
