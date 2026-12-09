# ==========================================
# PhishGuard AI - Local Analysis History
# ==========================================
"""
Lightweight JSON storage for analysis metadata.

Privacy note: only a short preview of the email is stored so the user can
recognise a past analysis. The full email body is never written to disk.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
HISTORY_PATH = PROJECT_ROOT / "data" / "analysis_history.json"
PREVIEW_LENGTH = 140
MAX_RECORDS = 200


def make_preview(email_text: str) -> str:
    """Normalise whitespace and keep only a short, recognisable excerpt."""

    clean = " ".join(str(email_text).split())
    if len(clean) > PREVIEW_LENGTH:
        return clean[:PREVIEW_LENGTH].rstrip() + "…"
    return clean


def create_record(email_text: str, result: dict[str, Any]) -> dict[str, Any]:
    """Build one history entry from a real inference result."""

    return {
        "timestamp": datetime.now().astimezone().isoformat(timespec="seconds"),
        "preview": make_preview(email_text),
        "prediction": result["label"],
        "is_phishing": bool(result["is_phishing"]),
        "confidence": round(float(result["confidence"]), 2),
        "token_count": int(result["token_count"]),
    }


def load_history(path: str | Path = HISTORY_PATH) -> list[dict[str, Any]]:
    """Load stored entries. Corrupt or unreadable files degrade to empty history."""

    path = Path(path)
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, OSError, json.JSONDecodeError, UnicodeDecodeError):
        return []

    if not isinstance(raw, list):
        return []

    required = {"timestamp", "preview", "prediction", "confidence"}
    return [
        entry for entry in raw
        if isinstance(entry, dict) and required.issubset(entry)
    ][-MAX_RECORDS:]


def save_history(records: list[dict[str, Any]], path: str | Path = HISTORY_PATH) -> bool:
    """Persist entries. Returns False when the filesystem is read-only."""

    path = Path(path)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(records[-MAX_RECORDS:], indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return True
    except OSError:
        return False


def append_record(record: dict[str, Any], path: str | Path = HISTORY_PATH) -> list[dict[str, Any]]:
    """Append a record and return the current (best-effort) history list."""

    records = load_history(path)
    records.append(record)
    save_history(records[-MAX_RECORDS:], path)
    return records[-MAX_RECORDS:]


def clear_history(path: str | Path = HISTORY_PATH) -> bool:
    """Remove the local history file. Returns True if nothing remains on disk."""

    path = Path(path)
    try:
        path.unlink(missing_ok=True)
        return True
    except OSError:
        return False


def summarize(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute real counts from available records only."""

    safe = sum(
        1 for entry in records
        if entry.get("prediction") == "Safe Email" or entry.get("is_phishing") is False
    )
    phishing = sum(
        1 for entry in records
        if entry.get("prediction") == "Phishing Email" or entry.get("is_phishing") is True
    )
    return {
        "total": len(records),
        "safe": safe,
        "phishing": phishing,
        "latest": records[-1] if records else None,
    }
