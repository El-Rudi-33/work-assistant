"""Webhook endpoint for Telnyx. Verify, store the raw message, answer fast. No model calls here.

Field paths for inbound WhatsApp events are inferred from Telnyx's `message.echo`
example; confirm them on the first real event (task SHB-009). Whatever the shape,
the full payload is stored, so nothing is lost if a path is wrong.
"""
import base64
import json
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from . import config, db
from .sender import LAST_PING


def verify(raw_body: bytes, signature_b64: str, timestamp: str, public_key_b64: str, now: float | None = None) -> bool:
    """Telnyx signs `{timestamp}|{raw body}` with Ed25519. Old timestamps are rejected (replays)."""
    try:
        if abs((now or time.time()) - int(timestamp)) > config.WEBHOOK_MAX_AGE_SECONDS:
            return False
        key = Ed25519PublicKey.from_public_bytes(base64.b64decode(public_key_b64))
        key.verify(base64.b64decode(signature_b64), timestamp.encode() + b"|" + raw_body)
        return True
    except (InvalidSignature, ValueError, TypeError):
        return False


def _number(value) -> str | None:
    if isinstance(value, dict):
        return value.get("phone_number")
    if isinstance(value, list) and value:
        return _number(value[0])
    return value or None


def handle_event(con, event: dict) -> str:
    """Store one Telnyx event. Returns what was done, for logs and tests."""
    data = event.get("data", {})
    kind = data.get("event_type")
    if kind not in ("message.received", "message.echo"):
        return f"ignored event {kind}"
    p = data.get("payload", {})
    body = p.get("body") if isinstance(p.get("body"), dict) else {}
    text = (body.get("text") or {}).get("body") if isinstance(body.get("text"), dict) else None
    text = text or p.get("text") or ""
    sender, recipient = _number(p.get("from")), _number(p.get("to"))
    ts = body.get("timestamp")
    received_at = (datetime.fromtimestamp(int(ts), timezone.utc).isoformat(timespec="seconds")
                   if ts else p.get("received_at") or data.get("occurred_at") or db.now())
    provider_id = body.get("foreign_id") or p.get("id") or data.get("id")

    if kind == "message.received" and config.ROBOT_NUMBER and recipient == config.ROBOT_NUMBER:
        # The broker wrote to the robot: this (re)opens the 24 h window. Not a message to process.
        db.set_state(con, LAST_PING, received_at)
        return "robot window refreshed"

    outbound = kind == "message.echo"   # he sent it from his app: kept for reference, not processed
    _, is_new = db.store_message(
        con, provider_id=provider_id, source="telnyx", direction="outbound" if outbound else "inbound",
        sender=sender, sender_name=None, recipient=recipient, received_at=received_at, body=text,
        payload=event, status="skipped" if outbound else "new")
    return "stored" if is_new else "duplicate delivery ignored"


class Handler(BaseHTTPRequestHandler):
    con = None   # set by serve()

    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("content-length", 0)))
        ok = verify(raw, self.headers.get("telnyx-signature-ed25519", ""),
                    self.headers.get("telnyx-timestamp", ""), config.TELNYX_PUBLIC_KEY)
        if not ok:
            self.send_response(401)
            self.end_headers()
            return
        try:
            handle_event(self.con, json.loads(raw))
            self.send_response(200)
        except Exception as e:   # noqa: BLE001 - a 5xx makes Telnyx retry the delivery
            self.log_error("could not store event: %s", e)
            self.send_response(500)
        self.end_headers()


def serve(port: int = 8080):
    if not config.TELNYX_PUBLIC_KEY:
        raise SystemExit("TELNYX_PUBLIC_KEY is not set")
    Handler.con = db.connect(config.DB_PATH)
    Handler.con.execute("PRAGMA busy_timeout = 5000")
    # One connection, one thread at a time: plenty for this volume, and no locking surprises.
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
