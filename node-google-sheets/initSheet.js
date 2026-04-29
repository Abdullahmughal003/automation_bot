/**
 * One-time: create a new spreadsheet with headers, or write headers to an existing ID.
 *
 * Usage:
 *   GOOGLE_APPLICATION_CREDENTIALS=./creds.json node initSheet.js
 *   GOOGLE_SHEETS_SPREADSHEET_ID=... node initSheet.js   # only headers
 *   node initSheet.js --create   # new file (prints ID)
 */

import dotenv from "dotenv";

import {
  createSpreadsheetWithHeaders,
  initializeSheetHeaders,
} from "./sheetLeadWriter.js";

dotenv.config();

const create = process.argv.includes("--create");

async function main() {
  if (create) {
    const { spreadsheetId, spreadsheetUrl } = await createSpreadsheetWithHeaders();
    console.log("Created spreadsheet:", spreadsheetUrl);
    console.log("Set GOOGLE_SHEETS_SPREADSHEET_ID=" + spreadsheetId);
    return;
  }

  const out = await initializeSheetHeaders();
  console.log("Headers written for:", out.spreadsheetId);
  console.log(out.headers.join(" | "));
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
