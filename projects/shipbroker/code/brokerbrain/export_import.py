"""Load a WhatsApp "Export chat" text file into the database, so the pipeline can be
tried on real conversations without any connection to WhatsApp."""
import hashlib
import re
from datetime import datetime, timezone

from . import db

# iOS:     [30/11/2026, 14:02:11] Name: text
# Android: 30/11/2026, 14:02 - Name: text
LINE = re.compile(
    r"^‎?\[?(\d{1,2})[/.](\d{1,2})[/.](\d{2,4}),? (\d{1,2}):(\d{2})(?::(\d{2}))?\]?(?: -)? ([^:]+): (.*)$")


def parse(text: str) -> list[dict]:
    messages = []
    for line in text.splitlines():
        m = LINE.match(line)
        if m:
            d, mo, y, h, mi, s, name, body = m.groups()
            y = int(y) + 2000 if len(y) == 2 else int(y)
            at = datetime(y, int(mo), int(d), int(h), int(mi), int(s or 0), tzinfo=timezone.utc)
            messages.append({"at": at.isoformat(timespec="seconds"), "name": name.strip(), "body": body})
        elif messages:
            messages[-1]["body"] += "\n" + line   # continuation of a multi-line message
    return messages


def import_file(con, path: str, me: str) -> int:
    """`me` is the broker's name as it appears in the export: his own lines are stored but not processed."""
    count = 0
    for m in parse(open(path, encoding="utf-8").read()):
        if "omitted>" in m["body"] or m["body"].startswith("<Media"):
            continue
        key = hashlib.sha256(f"{m['at']}|{m['name']}|{m['body']}".encode()).hexdigest()[:24]
        mine = m["name"] == me
        _, is_new = db.store_message(
            con, provider_id="export:" + key, source="export", direction="outbound" if mine else "inbound",
            sender=None, sender_name=m["name"], recipient=None, received_at=m["at"], body=m["body"].strip(),
            status="skipped" if mine else "new")
        count += is_new
    return count
