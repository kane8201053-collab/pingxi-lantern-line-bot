"""Small webhook for an internal connectivity test. Run with one worker."""
import json
import logging
import os
from concurrent.futures import ThreadPoolExecutor
from threading import BoundedSemaphore

from flask import Flask, request
from bot import reply, valid_signature

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024
executor = ThreadPoolExecutor(max_workers=6)
slots = BoundedSemaphore(6)

for key in ("GEMINI_API_KEY", "LINE_CHANNEL_SECRET", "LINE_CHANNEL_ACCESS_TOKEN"):
    if not os.getenv(key):
        raise RuntimeError(f"Missing environment variable {key}")


def deliver(event):
    try:
        reply(event)
    except Exception as error:
        logging.warning("LINE reply failed (%s)", getattr(error, "code", type(error).__name__))
    finally:
        slots.release()


@app.get("/")
def health():
    return "ok"


@app.post("/callback")
def callback():
    body = request.get_data()
    if not valid_signature(body, request.headers.get("X-Line-Signature", "")):
        return "", 403
    payload = json.loads(body)
    events = [e for e in payload.get("events", [])
              if e.get("type") == "message" and e.get("message", {}).get("type") == "text"
              and e.get("replyToken") and e.get("mode", "active") == "active"]
    # Reserve the entire batch before submitting any task.
    for i in range(len(events)):
        if not slots.acquire(blocking=False):
            for _ in range(i):
                slots.release()
            return "", 503
    for event in events:
        executor.submit(deliver, event)
    return "", 200
