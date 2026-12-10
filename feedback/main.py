"""The site's feedback box: takes a short message and saves it to a private bucket. Nothing else.

Runs on Cloud Run (deploy.sh here), one instance at most, so the limits below hold for the whole service. Abuse is
kept small rather than impossible: a message is at most MAX_CHARS, a browser at most PER_IP_HOUR an hour and
PER_IP_DAY a day, everyone together DAILY a day. Bots that fill the hidden field, post within MIN_SECONDS of opening
the box or paste in links get a thank-you and nothing is saved. Only the site's own pages are let in (CORS), and no
IP address or anything else about the sender is kept: just the message, when, and which page of the site (deploy.sh
also keeps Cloud Run's request log, which would hold addresses, out of Logging).

Locally, with no BUCKET set, messages go to ./inbox/ instead:
  python main.py   # then POST to http://localhost:8080
"""

import json
import os
import re
import secrets
import time
from collections import defaultdict, deque
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BUCKET = os.environ.get("BUCKET")
ORIGINS = {"https://lukewjudd.github.io", "http://localhost:5173"}
MAX_BODY = 8_000  # bytes
MAX_CHARS = 2_000
MIN_SECONDS = 3  # a person takes longer than this to write anything
MAX_LINKS = 2
PER_IP_HOUR, PER_IP_DAY, DAILY = 3, 10, 200

seen = defaultdict(deque)  # ip -> times it sent (kept in memory only, gone when the instance stops)
today = {"day": "", "n": 0}


def allowed(ip, now):
    """Under every limit? Counts this one if so."""
    day = datetime.now(UTC).strftime("%Y-%m-%d")
    if today["day"] != day:
        today.update(day=day, n=0)
        seen.clear()
    times = seen[ip]
    while times and now - times[0] > 86_400:
        times.popleft()
    if today["n"] >= DAILY or len(times) >= PER_IP_DAY or sum(now - t < 3_600 for t in times) >= PER_IP_HOUR:
        return False
    times.append(now)
    today["n"] += 1
    return True


def save(note):
    stamp = datetime.now(UTC)
    name = f"{stamp:%Y-%m-%d}/{stamp:%H%M%S}-{secrets.token_hex(3)}.json"
    body = json.dumps(note, ensure_ascii=False, indent=1)
    if BUCKET:
        from google.cloud import storage

        storage.Client().bucket(BUCKET).blob(name).upload_from_string(body, content_type="application/json")
    else:
        path = Path("inbox") / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body)


class Handler(BaseHTTPRequestHandler):
    def cors(self):
        origin = self.headers.get("Origin", "")
        if origin in ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Methods", "POST")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Vary", "Origin")
        return origin in ORIGINS

    def reply(self, code, text=""):
        self.send_response(code)
        self.cors()
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(text.encode())

    def do_OPTIONS(self):  # the browser asks first, for a JSON POST from another origin
        self.reply(204)

    def do_GET(self):
        self.reply(404)

    def do_POST(self):
        if self.headers.get("Origin") not in ORIGINS:
            return self.reply(403)
        size = int(self.headers.get("Content-Length") or 0)
        if not 0 < size <= MAX_BODY:
            return self.reply(413)
        try:
            data = json.loads(self.rfile.read(size))
            message = str(data.get("message", "")).strip()
        except (ValueError, AttributeError):
            return self.reply(400)
        if not message or len(message) > MAX_CHARS:
            return self.reply(400, f"Write something, up to {MAX_CHARS} characters.")
        bot = (
            data.get("website")  # the hidden field: people never see it
            or float(data.get("seconds") or 0) < MIN_SECONDS
            or len(re.findall(r"https?://|www\.", message)) > MAX_LINKS
        )
        if bot:
            return self.reply(204)  # a thank-you all the same, so there's nothing to learn from
        # Cloud Run adds the sender's address last: anything before it is whatever the sender wrote in
        ip = (self.headers.get("X-Forwarded-For") or self.client_address[0]).split(",")[-1].strip()
        if not allowed(ip, time.time()):
            return self.reply(429, "That's a lot of feedback: try again later.")
        page = str(data.get("page", ""))[:200]
        save({"time": datetime.now(UTC).isoformat(timespec="seconds"), "message": message, "page": page})
        self.reply(204)

    def log_message(self, *args):  # no request log: it would hold IP addresses
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("", int(os.environ.get("PORT", 8080))), Handler).serve_forever()
