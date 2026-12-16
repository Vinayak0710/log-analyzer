from collections import Counter
from pathlib import Path

import parser

SAMPLE = Path(__file__).parent.parent / "sample_logs" / "sample.log"


def test_parse_debug():
    e = parser.parse_line("2026-12-01 10:00:00 DEBUG hello", 1)
    assert e["level"] == "DEBUG" and e["timestamp"] == "2026-12-01 10:00:00"
    assert e["message"] == "hello" and e["line_number"] == 1


def test_parse_info():
    e = parser.parse_line("2026-12-01 10:00:00 INFO hello", 1)
    assert e["level"] == "INFO"


def test_parse_warning():
    e = parser.parse_line("2026-12-01 10:00:00 WARNING hello", 1)
    assert e["level"] == "WARNING"


def test_parse_error():
    e = parser.parse_line("2026-12-01 10:00:00 ERROR hello", 1)
    assert e["level"] == "ERROR"


def test_parse_critical():
    e = parser.parse_line("2026-12-01 10:00:00 CRITICAL hello", 1)
    assert e["level"] == "CRITICAL"


def test_lowercase_level():
    e = parser.parse_line("2026-12-01 10:00:00 info hello", 1)
    assert e["level"] == "INFO"


def test_warn_becomes_warning():
    e = parser.parse_line("2026-12-01 10:00:00 WARN hello", 1)
    assert e["level"] == "WARNING"


def test_milliseconds_stripped():
    e = parser.parse_line("2026-12-01 10:00:00,123 ERROR hello", 1)
    assert e["timestamp"] == "2026-12-01 10:00:00" and e["level"] == "ERROR"


def test_unparsed_line_kept():
    e = parser.parse_line("not a log line", 7)
    assert e["level"] == "UNPARSED" and e["timestamp"] is None
    assert e["message"] == "not a log line" and e["line_number"] == 7


def test_impossible_date_is_unparsed():
    e = parser.parse_line("2026-13-45 10:00:00 ERROR bad date", 1)
    assert e["level"] == "UNPARSED" and e["timestamp"] is None
    assert e["message"] == "2026-13-45 10:00:00 ERROR bad date"


def test_blank_lines_skipped():
    entries = parser.parse_text("\n2026-12-01 10:00:00 INFO hi\n\n   \n2026-12-01 10:01:00 ERROR boom\n")
    assert len(entries) == 2
    assert [e["line_number"] for e in entries] == [2, 5]


def test_sample_log_level_counts():
    entries = parser.parse_text(SAMPLE.read_text())
    counts = Counter(e["level"] for e in entries)
    assert counts == {"DEBUG": 8, "INFO": 12, "WARNING": 6,
                      "ERROR": 4, "UNPARSED": 2}
