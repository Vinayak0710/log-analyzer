import db


def _entry(upload_id, line_number, level, message):
    return {"line_number": line_number, "timestamp": None,
            "level": level, "message": message}


def test_get_top_messages(monkeypatch, tmp_path):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    db.init_db()
    entries = [
        _entry(0, 1, "ERROR", "boom"),
        _entry(0, 2, "ERROR", "boom"),
        _entry(0, 3, "ERROR", "boom"),
        _entry(0, 4, "ERROR", "other"),
        _entry(0, 5, "CRITICAL", "fatal"),
        _entry(0, 6, "INFO", "boom"),  # INFO must not appear in results
    ]
    upload_id = db.save_upload("t.log", entries)

    top = db.get_top_messages(upload_id)
    assert [(r["message"], r["count"]) for r in top] == [
        ("boom", 3), ("fatal", 1), ("other", 1)]
    # tie between fatal/other broken alphabetically by the ORDER BY


def test_get_top_messages_empty(monkeypatch, tmp_path):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "empty.db"))
    db.init_db()
    upload_id = db.save_upload("t.log", [_entry(0, 1, "INFO", "hi")])
    assert db.get_top_messages(upload_id) == []
