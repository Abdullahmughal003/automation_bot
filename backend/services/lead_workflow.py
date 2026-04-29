"""
Post-routing lead workflow: mocked notifications + sheet persistence.

`sheets_service.save_lead` is the operational equivalent of Node's `writeLeadToSheet()`
(`node-google-sheets/sheetLeadWriter.js`) for this repo's FastAPI path—both persist the full record.
"""

from __future__ import annotations

import json
import logging
from typing import Any

from pydantic import BaseModel, Field

from backend.services.sheets import sheets_service
from backend.utils.config import config

log = logging.getLogger(__name__)


class ChatWorkflowSummary(BaseModel):
    """Returned to the chat client after a finalized lead pipeline run."""

    routing_path: str = Field(description="Qualified path A/B/C")
    clarity_call_booking_url: str | None = Field(
        default=None,
        description="Microsoft Bookings-style URL when Path A is awarded",
    )
    mocked_founder_webhook: bool = False
    mocked_nurture_sequence: bool = False
    sheet_logged: bool = False


def write_lead_to_sheet(lead_record: dict[str, Any], full_transcript: str) -> None:
    """Append the full lead row to Google Sheets (gspread)—Node SDK parity purpose: Node `writeLeadToSheet`."""
    sheets_service.save_lead(lead_record, full_transcript)


def _mock_notify_founder_webhook(routing_path: str, lead_record: dict[str, Any]) -> None:
    """Simulates POST notify to internal founder endpoint (Path A routing signal)."""
    payload = {"event": "lead.routed.path_a", "routing_path": routing_path, "lead": lead_record}
    log.warning(
        "[MOCK FOUNDER WEBHOOK] POST /internal/leads/route-notify — %s",
        json.dumps(payload, default=str)[:1200],
    )


def _mock_trigger_nurture_email(lead_record: dict[str, Any]) -> None:
    """Simulates scheduling the nurture drip for Path B."""
    addr = lead_record.get("email") or "unknown"
    log.warning("[MOCK NURTURE EMAIL] Sequence queued — recipient_hint=%s", addr)


def finalize_lead_workflow(
    routing_path: str | None,
    lead_record: dict[str, Any],
    full_transcript: str,
) -> ChatWorkflowSummary:
    """Run sheet write for every path plus path-specific mocks."""
    rp = routing_path if routing_path in ("A", "B", "C") else "C"

    write_lead_to_sheet(lead_record, full_transcript)

    summary = ChatWorkflowSummary(routing_path=rp, sheet_logged=True)

    if rp == "A":
        _mock_notify_founder_webhook(rp, lead_record)
        summary.mocked_founder_webhook = True
        summary.clarity_call_booking_url = config.CLARITY_CALL_MICROSOFT_BOOKINGS_URL.strip() or None
    elif rp == "B":
        _mock_trigger_nurture_email(lead_record)
        summary.mocked_nurture_sequence = True

    return summary
