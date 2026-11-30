"""Getting a rewritten message to the broker.

The Telnyx sender is deliberately not written yet: the send call and the
template fallback must be checked against Telnyx's docs with a real account
(task SHB-009). Until then messages stay in the `outbox` table, which is also
what the tests read.
"""
from datetime import datetime, timedelta, timezone
from typing import Protocol

from . import config, db

LAST_PING = "robot_last_inbound_at"   # last time the broker wrote to the robot number


def window_open(con, at: datetime | None = None) -> bool:
    """WhatsApp lets the robot send free-form text only within 24 h of his last message to it."""
    last = db.get_state(con, LAST_PING)
    if not last:
        return False
    at = at or datetime.now(timezone.utc)
    return at - datetime.fromisoformat(last) < timedelta(hours=config.SERVICE_WINDOW_HOURS)


class Sender(Protocol):
    def send(self, con, outbox_id: int, text: str) -> str | None:
        """Deliver one message. Return the provider's id, or None if it was not sent."""


class OutboxOnly:
    """Sends nothing: the message waits in the outbox. Used for offline runs and tests."""

    def send(self, con, outbox_id: int, text: str) -> None:
        return None


class TelnyxSender:
    def send(self, con, outbox_id: int, text: str) -> str | None:
        raise NotImplementedError(
            "Write this once the Telnyx account and the robot number exist: send `text` from "
            "config.ROBOT_NUMBER to config.BROKER_NUMBER when window_open(con); otherwise send the "
            "approved template first. Then store the returned id and sent_at on the outbox row.")
