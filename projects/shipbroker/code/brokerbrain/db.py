"""SQLite storage. The raw message is written before anything else touches it."""
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY,
    provider_id TEXT UNIQUE,          -- Telnyx/WhatsApp id, or a hash for imported exports
    source TEXT NOT NULL,             -- 'telnyx' | 'export'
    direction TEXT NOT NULL,          -- 'inbound' (someone wrote to him) | 'outbound' (he wrote, echo)
    sender TEXT, sender_name TEXT, recipient TEXT,
    received_at TEXT NOT NULL,        -- ISO, UTC
    body TEXT NOT NULL DEFAULT '',
    payload TEXT,                     -- raw provider JSON, untouched
    status TEXT NOT NULL DEFAULT 'new',   -- new | done | error | skipped
    decision TEXT,                    -- summary of what the pipeline did with it
    attempts INTEGER NOT NULL DEFAULT 0,
    error TEXT
);
CREATE TABLE IF NOT EXISTS facts (
    id INTEGER PRIMARY KEY,
    message_id INTEGER NOT NULL REFERENCES messages(id),
    kind TEXT NOT NULL,
    fields TEXT NOT NULL,             -- Fact as JSON
    supersedes INTEGER REFERENCES facts(id),   -- set when this fact updates an older one
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS fact_sources (  -- "also received from"
    fact_id INTEGER NOT NULL REFERENCES facts(id),
    message_id INTEGER NOT NULL REFERENCES messages(id),
    sender TEXT, sender_name TEXT,
    PRIMARY KEY (fact_id, message_id)
);
CREATE TABLE IF NOT EXISTS outbox (
    id INTEGER PRIMARY KEY,
    message_id INTEGER NOT NULL REFERENCES messages(id),
    fact_id INTEGER REFERENCES facts(id),
    label TEXT NOT NULL,              -- new | update | possible_duplicate
    text TEXT NOT NULL,
    created_at TEXT NOT NULL,
    sent_at TEXT, provider_id TEXT
);
CREATE TABLE IF NOT EXISTS suppressed (   -- duplicates the broker did not receive; feeds the daily recap
    id INTEGER PRIMARY KEY,
    message_id INTEGER NOT NULL REFERENCES messages(id),
    fact_id INTEGER NOT NULL REFERENCES facts(id),
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS state (key TEXT PRIMARY KEY, value TEXT);
"""


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def connect(path) -> sqlite3.Connection:
    if str(path) != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA journal_mode=WAL")
    con.executescript(SCHEMA)
    return con


def store_message(con, *, provider_id, source, direction, sender, sender_name, recipient,
                  received_at, body, payload=None, status="new") -> tuple[int, bool]:
    """Insert a raw message. Returns (id, is_new).

    A provider can deliver the same id twice, and the first copy can be empty
    (WhatsApp error 131060 followed by the real content). So a repeat is only
    ignored when we already hold a body; otherwise the real content replaces it.
    """
    row = con.execute("SELECT id, body FROM messages WHERE provider_id = ?", (provider_id,)).fetchone()
    payload_json = json.dumps(payload) if payload is not None else None
    if row is None:
        cur = con.execute(
            "INSERT INTO messages (provider_id, source, direction, sender, sender_name, recipient,"
            " received_at, body, payload, status) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (provider_id, source, direction, sender, sender_name, recipient, received_at, body or "",
             payload_json, status if body else "skipped"))
        con.commit()
        return cur.lastrowid, True
    if not row["body"] and body:
        con.execute("UPDATE messages SET body = ?, payload = ?, status = ?, attempts = 0, error = NULL"
                    " WHERE id = ?", (body, payload_json, status, row["id"]))
        con.commit()
        return row["id"], True
    return row["id"], False


def next_message(con):
    return con.execute("SELECT * FROM messages WHERE status = 'new' ORDER BY received_at, id LIMIT 1").fetchone()


def set_state(con, key, value):
    con.execute("INSERT INTO state (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (key, value))
    con.commit()


def get_state(con, key):
    row = con.execute("SELECT value FROM state WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else None
