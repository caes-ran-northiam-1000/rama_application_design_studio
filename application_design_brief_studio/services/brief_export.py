"""Markdown brief generation, independent of the Qt interface."""
from __future__ import annotations

import datetime as dt
import re

from ..schema import SECTIONS


_SPECIALS = "\\\\*_{}[]<>#+.!|~-" + chr(96)
_MARKDOWN_SPECIALS = re.compile("(" + "|".join(re.escape(char) for char in _SPECIALS) + ")")


def md_escape(value: object) -> str:
    """Render user-entered plain text without letting it alter document structure."""
    text = str(value).replace("\r", "")
    return "\n".join(_MARKDOWN_SPECIALS.sub(r"\\\1", line) for line in text.split("\n")).strip()


def _choice_value(value: dict) -> str:
    choice = value.get("choice", "")
    custom = value.get("custom", "")
    if choice == "Other / Custom" and custom:
        choice = custom
    elif custom and choice:
        choice = f"{choice} — {custom}"
    choice = md_escape(choice)
    detail = value.get("detail", "")
    if value.get("recommended"):
        choice = f"**Recommended starting point — confirm:** {choice}"
    if detail:
        choice += "\n\n" + md_escape(detail)
    return choice


def build_brief(values: dict, product_type: str = "Application") -> str:
    name = md_escape(values.get("product_name") or "Untitled product")
    today = dt.date.today().isoformat()
    out = [f"# {name} — {md_escape(product_type)} Design Brief", "",
           f"> **Status:** {md_escape(values.get('version_status') or 'Draft')}  \n"
           f"> **Owner:** {md_escape(values.get('brief_owner') or 'Unassigned')}  \n"
           f"> **Generated:** {today}", ""]
    summary = (values.get("executive_summary") or "").strip()
    if summary:
        out += ["## Executive summary", "", md_escape(summary), ""]
    out += [
        "## Brief discipline", "",
        "This brief records current intent. Recommended starting points are clearly marked and must be confirmed. "
        "Blank fields remain open decisions, not implied requirements. Confirm measurable criteria, owners, "
        "applicable regulations and platform support before delivery commitments.", ""
    ]
    for number, title, fields in SECTIONS:
        rows = []
        for spec in fields:
            value = values.get(spec["key"])
            if isinstance(value, dict) and "selected" in value:
                selected = value.get("selected") or []
                if selected:
                    items = [f"- [x] {md_escape(item)}" for item in selected]
                    if value.get("recommended"):
                        items.insert(0, "- _Suggested starting points — confirm before treating as requirements._")
                    rows.append((spec["label"], "\n".join(items)))
            elif isinstance(value, list):
                if value:
                    rows.append((spec["label"], "\n".join(f"- [x] {md_escape(item)}" for item in value)))
            elif isinstance(value, dict) and "choice" in value:
                if value.get("choice") or value.get("custom") or value.get("detail"):
                    rows.append((spec["label"], _choice_value(value)))
            elif value is not None and str(value).strip():
                rows.append((spec["label"], md_escape(value)))
        if rows:
            out += [f"## {number}. {title}", ""]
            for label, value in rows:
                out += [f"### {md_escape(label)}", "", value, ""]
    out += [
        "## Decisions and unresolved items", "",
        "Review every blank field and each item under **Open questions** with its accountable owner. "
        "Record the decision, rationale, date and downstream impact before the relevant milestone.", "",
        "## Approval", "",
        "| Role | Name | Decision | Date |", "|---|---|---|---|",
        "| Product owner |  |  |  |",
        "| Design lead |  |  |  |",
        "| Engineering lead |  |  |  |",
        "| Security / privacy / compliance (as applicable) |  |  |  |", ""
    ]
    return "\n".join(out)
