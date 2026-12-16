"""Pure log-line parsing. No Flask, no database — easy to test in isolation."""

import re
from datetime import datetime

# Optional fractional seconds: either ",123" or ".123" after the seconds.
LINE_RE = re.compile(
    r"^(?P<ts>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})(?:[,.]\d{1,6})? "
    r"(?P<level>[A-Za-z]+)\s+(?P<message>.*)$"
)

ALLOWED_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}


def _normalize_level(raw: str) -> str:
    level = raw.upper()
    if level == "WARN":  # common alias, kept as WARNING for consistency
        return "WARNING"
    return level if level in ALLOWED_LEVELS else "UNPARSED"


def parse_line(line: str, line_number: int) -> dict:
    """Parse one line. Unmatched lines are kept as UNPARSED, never dropped."""
    match = LINE_RE.match(line)
    if not match:
        return {"line_number": line_number, "timestamp": None,
                "level": "UNPARSED", "message": line}

    level = _normalize_level(match.group("level"))
    if level == "UNPARSED":
        # Matched the shape but had an unknown level: treat the whole line as raw.
        return {"line_number": line_number, "timestamp": None,
                "level": "UNPARSED", "message": line}

    try:
        ts = datetime.strptime(match.group("ts"), "%Y-%m-%d %H:%M:%S")
    except ValueError:
        # Regex only checks shape; impossible dates (month 13) must not crash.
        return {"line_number": line_number, "timestamp": None,
                "level": "UNPARSED", "message": line}
    return {"line_number": line_number, "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
            "level": level, "message": match.group("message")}


def parse_text(text: str) -> list[dict]:
    """Parse a whole file, skipping blank lines but preserving line numbers."""
    entries = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        entries.append(parse_line(line.rstrip("\n"), line_number))
    return entries
