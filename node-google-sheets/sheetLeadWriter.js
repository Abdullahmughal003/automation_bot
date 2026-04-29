/**
 * Google Sheets helpers: initialize headers + append lead rows.
 *
 * Auth (pick one):
 *   • OAuth Web client: GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_OAUTH_REFRESH_TOKEN
 *   • Service account: GOOGLE_SERVICE_ACCOUNT_JSON or GOOGLE_APPLICATION_CREDENTIALS
 *
 *      GOOGLE_SHEETS_SPREADSHEET_ID (required except when creating spreadsheet)
 *      GOOGLE_SHEETS_TAB_NAME (optional, default Sheet1)
 */

import { google } from "googleapis";
import dotenv from "dotenv";

import { getSheetsAuth } from "./googleAuth.js";

dotenv.config();

export const HEADER_ROW = [
  "Timestamp",
  "Name",
  "Email",
  "Company",
  "Industry",
  "Revenue Stage",
  "Problem Pattern",
  "Urgency",
  "Routing Path",
  "Conversation Summary",
  "Transcript",
  "Decision-Authority Indicator",
];

/**
 * @returns {Promise<import('googleapis').google.sheets_v4.Sheets>}
 */
export async function getSheetsClient() {
  const auth = await getSheetsAuth();
  return google.sheets({ version: "v4", auth });
}

function rawTabName() {
  return process.env.GOOGLE_SHEETS_TAB_NAME?.trim() || "Sheet1";
}

/** Quoted sheet name for A1 ranges (escaped apostrophes per Sheets spec). */
function quoteTabForA1(name) {
  if (/^[A-Za-z0-9_]+$/.test(name) && !/^\d/.test(name)) {
    return name;
  }
  return `'${name.replace(/'/g, "''")}'`;
}

/**
 * Builds A1 range for header row based on GOOGLE_SHEETS_TAB_NAME.
 */
function headerRangeForTab() {
  return `${quoteTabForA1(rawTabName())}!A1:L1`;
}

/**
 * Writes HEADER_ROW to row 1 (overwrites headers). Call once per workbook/tab or when resetting.
 *
 * @param {string} [spreadsheetId] – defaults to GOOGLE_SHEETS_SPREADSHEET_ID
 */
export async function initializeSheetHeaders(spreadsheetId) {
  const id =
    spreadsheetId?.trim() || process.env.GOOGLE_SHEETS_SPREADSHEET_ID?.trim();
  if (!id) {
    throw new Error("Missing spreadsheet id (arg or GOOGLE_SHEETS_SPREADSHEET_ID).");
  }
  const sheets = await getSheetsClient();

  await sheets.spreadsheets.values.update({
    spreadsheetId: id,
    range: headerRangeForTab(),
    valueInputOption: "RAW",
    requestBody: { values: [HEADER_ROW] },
  });

  return { spreadsheetId: id, headers: HEADER_ROW };
}

/**
 * Creates a blank spreadsheet titled from env GOOGLE_NEW_SPREADSHEET_TITLE or default,
 * writes headers to first sheet "Sheet1" (rename tab afterwards in UI if desired).
 *
 * Prints new ID so you can set GOOGLE_SHEETS_SPREADSHEET_ID.
 */
export async function createSpreadsheetWithHeaders(title) {
  const sheets = await getSheetsClient();

  const res = await sheets.spreadsheets.create({
    requestBody: {
      properties: {
        title:
          title ||
          process.env.GOOGLE_NEW_SPREADSHEET_TITLE ||
          "Lead Intake Automation",
      },
      sheets: [
        {
          properties: {
            title: rawTabName(),
            gridProperties: { rowCount: 1000 },
          },
        },
      ],
    },
  });

  const newId = res.data.spreadsheetId;
  if (!newId) throw new Error("Spreadsheet creation failed");

  await initializeSheetHeaders(newId);

  return { spreadsheetId: newId, spreadsheetUrl: res.data.spreadsheetUrl };
}

/**
 * @typedef {Object} LeadData
 * @property {string} [timestamp] ISO8601; defaults to new Date().toISOString()
 * @property {string} [name]
 * @property {string} [email]
 * @property {string} [company]
 * @property {string} [industry]
 * @property {string} [revenueStage]
 * @property {string} [problemPattern]
 * @property {string} [urgency]
 * @property {string} [routingPath]
 * @property {string} [conversationSummary]
 * @property {string} [transcript]
 * @property {string|boolean|null} [decisionAuthorityIndicator]
 */

/**
 * Append one row in HEADER_ROW order after the header row (uses SHEETS append API → next empty row).
 *
 * @param {LeadData} leadData
 * @param {string} [spreadsheetId]
 */
export async function writeLeadToSheet(leadData, spreadsheetId) {
  const id =
    spreadsheetId?.trim() ||
    process.env.GOOGLE_SHEETS_SPREADSHEET_ID?.trim();

  if (!id) {
    throw new Error("Missing spreadsheet id (arg or GOOGLE_SHEETS_SPREADSHEET_ID).");
  }

  const row = rowFromLeadData(leadData);
  const sheets = await getSheetsClient();

  const range = `${quoteTabForA1(rawTabName())}!A:L`;

  await sheets.spreadsheets.values.append({
    spreadsheetId: id,
    range,
    valueInputOption: "USER_ENTERED",
    insertDataOption: "INSERT_ROWS",
    requestBody: { values: [row] },
  });

  return { appended: row.length };
}

/** @param {LeadData} leadData */
export function rowFromLeadData(leadData = {}) {
  const ts =
    typeof leadData.timestamp === "string" && leadData.timestamp
      ? leadData.timestamp
      : new Date().toISOString();

  const dai =
    leadData.decisionAuthorityIndicator === undefined ||
    leadData.decisionAuthorityIndicator === null
      ? ""
      : typeof leadData.decisionAuthorityIndicator === "boolean"
        ? leadData.decisionAuthorityIndicator
          ? "Yes"
          : "No"
        : String(leadData.decisionAuthorityIndicator);

  return [
    ts,
    stringOrBlank(leadData.name),
    stringOrBlank(leadData.email),
    stringOrBlank(leadData.company),
    stringOrBlank(leadData.industry),
    stringOrBlank(leadData.revenueStage),
    stringOrBlank(leadData.problemPattern),
    stringOrBlank(leadData.urgency),
    stringOrBlank(leadData.routingPath),
    stringOrBlank(leadData.conversationSummary),
    stringOrBlank(leadData.transcript),
    dai,
  ];
}

function stringOrBlank(v) {
  if (v === undefined || v === null) return "";
  return String(v);
}
