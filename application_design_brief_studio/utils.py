"""Small shared helpers."""
import re


def safe_filename(value: str, fallback: str = "application_design_brief") -> str:
    """Return a portable filename stem, without a path or unsafe punctuation."""
    stem = re.sub(r"[^\w.-]+", "_", (value or "").strip(), flags=re.UNICODE)
    stem = stem.strip("._-")
    return stem[:100] or fallback

