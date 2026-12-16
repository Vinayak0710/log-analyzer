"""Routes only — parsing lives in parser.py, SQL in db.py."""

import logging
import os
from datetime import datetime

from flask import (Flask, abort, flash, redirect, render_template,
                   request, url_for)
from werkzeug.exceptions import RequestEntityTooLarge

import db
import parser

db.init_db()  # ensure schema exists even under `flask run`

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-secret")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB

ALLOWED_EXTENSIONS = {".log", ".txt"}
LEVELS = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL", "UNPARSED"]


def _valid_extension(filename: str) -> bool:
    return os.path.splitext(filename)[1].lower() in ALLOWED_EXTENSIONS


def _normalize_dt(value: str | None) -> str | None:
    """datetime-local gives 'YYYY-MM-DDTHH:MM'; our stored format uses a space
    and seconds, so pad/convert or the string comparison silently misbehaves."""
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value)
    except ValueError:
        return "INVALID"
    return dt.strftime("%Y-%m-%d %H:%M:%S")


@app.errorhandler(RequestEntityTooLarge)
def too_large(_error):
    logger.warning("Rejected upload: file over 5 MB")
    flash("File is too large (max 5 MB).", "error")
    return redirect(url_for("index"))


@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404


@app.route("/")
def index():
    return render_template("index.html", uploads=db.list_uploads())


@app.route("/upload", methods=["POST"])
def upload():
    file = request.files.get("file")
    if file is None or not file.filename:
        logger.warning("Upload rejected: no file")
        flash("Please choose a file to upload.", "error")
        return redirect(url_for("index"))
    if not _valid_extension(file.filename):
        logger.warning("Upload rejected: bad extension %s", file.filename)
        flash("Only .log and .txt files are allowed.", "error")
        return redirect(url_for("index"))

    raw = file.read()
    text = raw.decode("utf-8", errors="replace")
    if not text.strip():
        logger.warning("Upload rejected: empty file %s", file.filename)
        flash("File is empty or contains only whitespace.", "error")
        return redirect(url_for("index"))

    entries = parser.parse_text(text)
    upload_id = db.save_upload(file.filename, entries)
    unparsed = sum(1 for e in entries if e["level"] == "UNPARSED")
    logger.info("Upload saved: id=%s filename=%s lines=%d unparsed=%d",
                upload_id, file.filename, len(entries), unparsed)
    return redirect(url_for("upload_detail", upload_id=upload_id))


@app.route("/uploads/<int:upload_id>")
def upload_detail(upload_id):
    upload = db.get_upload(upload_id)
    if upload is None:
        abort(404)

    filters = {
        "level": request.args.get("level") or None,
        "start": request.args.get("start") or None,
        "end": request.args.get("end") or None,
        "keyword": request.args.get("keyword") or None,
    }
    start, end = _normalize_dt(filters["start"]), _normalize_dt(filters["end"])
    if start == "INVALID" or end == "INVALID":
        logger.warning("Invalid date filter ignored for upload %s", upload_id)
        flash("Invalid date filter — showing unfiltered by date.", "warning")
        start = end = None

    rows, total = db.get_entries(
        upload_id, filters["level"], start, end, filters["keyword"])
    counts = db.get_level_counts(upload_id)
    top_messages = db.get_top_messages(upload_id)
    return render_template(
        "upload_detail.html", upload=upload, counts=counts, rows=rows,
        total=total, limit=500, filters=filters, levels=LEVELS,
        top_messages=top_messages)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
