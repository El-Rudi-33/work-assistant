"""Process stored messages one at a time: extract, check duplicates, rewrite, queue in the outbox.

Sending is a separate step (flush_outbox) so a failed send never re-runs the model calls
and a failed model call never leaves a half-sent message.
"""
import json
from datetime import datetime, timedelta, timezone

from . import config, db
from .dedupe import best_match
from .llm import Llm, LlmRefused, LlmRetryable
from .models import Fact
from .sender import OutboxOnly, Sender

PREFIX = {"new": "", "update": "UPDATE\n", "possible_duplicate": "POSSIBLE DUPLICATE\n"}


def _candidates(con, kind: str, received_at: str) -> list[tuple[int, Fact]]:
    since = (datetime.fromisoformat(received_at) - timedelta(days=config.DEDUPE_LOOKBACK_DAYS)).isoformat()
    rows = con.execute(
        "SELECT f.id, f.fields FROM facts f JOIN messages m ON m.id = f.message_id"
        " WHERE f.kind = ? AND m.received_at >= ?"
        " AND f.id NOT IN (SELECT supersedes FROM facts WHERE supersedes IS NOT NULL)",
        (kind, since)).fetchall()
    return [(r["id"], Fact.model_validate_json(r["fields"])) for r in rows]


def _add_source(con, fact_id: int, msg) -> None:
    con.execute("INSERT OR IGNORE INTO fact_sources (fact_id, message_id, sender, sender_name) VALUES (?,?,?,?)",
                (fact_id, msg["id"], msg["sender"], msg["sender_name"]))


def process_message(con, msg, llm: Llm) -> str:
    """Run one message through the pipeline. Returns the decision string stored on the message."""
    extraction = llm.extract(msg["body"], msg["received_at"])
    if not extraction.is_business or not extraction.facts:
        return "ignored: not business"
    decisions = []
    for fact in extraction.facts:
        verdict, match = best_match(fact, _candidates(con, fact.kind, msg["received_at"]))
        if verdict == "same":
            # Same fact from another message: nothing is sent, the source is recorded.
            _add_source(con, match, msg)
            con.execute("INSERT INTO suppressed (message_id, fact_id, created_at) VALUES (?,?,?)",
                        (msg["id"], match, db.now()))
            decisions.append(f"suppressed: duplicate of fact {match}")
            continue
        cur = con.execute(
            "INSERT INTO facts (message_id, kind, fields, supersedes, created_at) VALUES (?,?,?,?,?)",
            (msg["id"], fact.kind, fact.model_dump_json(), match if verdict == "update" else None, db.now()))
        fact_id = cur.lastrowid
        _add_source(con, fact_id, msg)
        text = PREFIX[verdict] + llm.rewrite(fact, msg["body"])
        con.execute("INSERT INTO outbox (message_id, fact_id, label, text, created_at) VALUES (?,?,?,?,?)",
                    (msg["id"], fact_id, verdict, text, db.now()))
        decisions.append(f"queued: {verdict}" + (f" (see fact {match})" if match else ""))
    return "; ".join(decisions)


def flush_outbox(con, sender: Sender) -> int:
    """Send every queued message that has not gone out yet, oldest first."""
    sent = 0
    for row in con.execute("SELECT id, text FROM outbox WHERE sent_at IS NULL ORDER BY id").fetchall():
        provider_id = sender.send(con, row["id"], row["text"])
        if not provider_id:
            break   # not sent (window closed, provider down): keep the order, try again next run
        con.execute("UPDATE outbox SET sent_at = ?, provider_id = ? WHERE id = ?", (db.now(), provider_id, row["id"]))
        con.commit()
        sent += 1
    return sent


def run(con, llm: Llm, sender: Sender | None = None, limit: int | None = None) -> int:
    """Process pending messages, oldest first, then send what is queued. Returns how many were handled."""
    sender = sender or OutboxOnly()
    handled = 0
    while limit is None or handled < limit:
        msg = db.next_message(con)
        if msg is None:
            break
        handled += 1
        try:
            decision = process_message(con, msg, llm)
            con.execute("UPDATE messages SET status = 'done', decision = ?, error = NULL WHERE id = ?",
                        (decision, msg["id"]))
            con.commit()
        except LlmRetryable as e:
            con.rollback()
            attempts = msg["attempts"] + 1
            status = "error" if attempts >= config.MAX_ATTEMPTS else "new"
            con.execute("UPDATE messages SET attempts = ?, status = ?, error = ? WHERE id = ?",
                        (attempts, status, str(e), msg["id"]))
            con.commit()
            break   # the service is struggling: stop this run, the next one picks the message up again
        except (LlmRefused, Exception) as e:   # noqa: BLE001 - park the message, keep the queue moving
            con.rollback()
            con.execute("UPDATE messages SET status = 'error', error = ? WHERE id = ?",
                        (f"{type(e).__name__}: {e}", msg["id"]))
            con.commit()
    flush_outbox(con, sender)
    return handled


def report(con, day: str | None = None) -> dict:
    """Counts for one UTC day (default today) plus the duplicates the broker did not receive."""
    day = day or datetime.now(timezone.utc).date().isoformat()
    def count(sql, *a):
        return con.execute(sql, a).fetchone()[0]
    like = day + "%"
    return {
        "day": day,
        "received": count("SELECT COUNT(*) FROM messages WHERE direction='inbound' AND received_at LIKE ?", like),
        "pending": count("SELECT COUNT(*) FROM messages WHERE status='new'"),
        "errors": count("SELECT COUNT(*) FROM messages WHERE status='error'"),
        "queued_for_broker": count("SELECT COUNT(*) FROM outbox WHERE created_at LIKE ?", like),
        "suppressed": [
            {"message": r["body"], "from": r["sender_name"] or r["sender"], "duplicate_of_fact": r["fact_id"],
             "first_seen_fields": json.loads(r["fields"])}
            for r in con.execute(
                "SELECT m.body, m.sender, m.sender_name, s.fact_id, f.fields FROM suppressed s"
                " JOIN messages m ON m.id = s.message_id JOIN facts f ON f.id = s.fact_id"
                " WHERE s.created_at LIKE ?", (like,))],
    }
