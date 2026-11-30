"""Decide whether a fact is new, an update, a duplicate, or a possible duplicate.

Compares extracted facts, never message text or message ids. Deterministic on
purpose: this is the code that decides what the broker does NOT see, so every
outcome must be explainable from the fields.

When in doubt the answer is 'possible_duplicate' (sent, flagged), never 'same'
(suppressed): a wrongly hidden message costs more than a repeated one.
"""
import re
from datetime import date
from typing import Literal, Optional

from . import config
from .models import Fact

Verdict = Literal["new", "same", "update", "possible_duplicate"]
_RANK = {"same": 3, "update": 2, "possible_duplicate": 1, "new": 0}


def norm(value: Optional[str], aliases: dict[str, str] | None = None) -> Optional[str]:
    if not value:
        return None
    v = re.sub(r"[^a-z0-9 ]", " ", value.lower())
    v = re.sub(r"\s+", " ", v).strip()
    return (aliases or {}).get(v, v) or None


def _eq(a, b) -> bool:
    return a is not None and a == b


def _close(a: Optional[float], b: Optional[float]) -> bool:
    if a is None or b is None:
        return a is None and b is None
    return abs(a - b) <= config.QUANTITY_TOLERANCE * max(a, b)


def _d(s: Optional[str]) -> Optional[date]:
    try:
        return date.fromisoformat(s) if s else None
    except ValueError:
        return None


def _window(start, end) -> tuple:
    """A date window as a comparable pair; a single date fills both ends."""
    a, b = _d(start), _d(end)
    return (a or b, b or a)


def _overlap(a1, a2, b1, b2) -> Optional[bool]:
    """True/False when both windows are known, None when either is unknown."""
    a1, a2, b1, b2 = _d(a1), _d(a2), _d(b1), _d(b2)
    a1, a2, b1, b2 = a1 or a2, a2 or a1, b1 or b2, b2 or b1
    if a1 is None or b1 is None:
        return None
    return a1 <= b2 and b1 <= a2


def compare(new: Fact, old: Fact) -> Verdict:
    if new.kind != old.kind:
        return "new"
    if new.kind == "cargo_request":
        prod = _eq(norm(new.product, config.PRODUCT_ALIASES), norm(old.product, config.PRODUCT_ALIASES))
        load = _eq(norm(new.load_port, config.PORT_ALIASES), norm(old.load_port, config.PORT_ALIASES))
        disch = _eq(norm(new.discharge_port, config.PORT_ALIASES), norm(old.discharge_port, config.PORT_ALIASES))
        dates = _overlap(new.laycan_start, new.laycan_end, old.laycan_start, old.laycan_end)
        if prod and load and disch:
            # Same cargo. Identical details -> duplicate; changed quantity or dates -> update.
            same_dates = _window(new.laycan_start, new.laycan_end) == _window(old.laycan_start, old.laycan_end)
            return "same" if _close(new.quantity_mt, old.quantity_mt) and same_dates else "update"
        if prod and (load or disch) and dates is not False:
            return "possible_duplicate"
        return "new"
    if new.kind == "vessel_position":
        if _eq(norm(new.vessel_name), norm(old.vessel_name)):
            port = _eq(norm(new.open_port, config.PORT_ALIASES), norm(old.open_port, config.PORT_ALIASES))
            same_dates = _window(new.open_from, new.open_to) == _window(old.open_from, old.open_to)
            return "same" if port and same_dates else "update"
        return "new"
    return "new"   # market_info / other: never suppressed


def best_match(new: Fact, candidates: list[tuple[int, Fact]]) -> tuple[Verdict, Optional[int]]:
    """Return the strongest verdict against earlier facts, and the id of the fact it matched."""
    verdict, match = "new", None
    for fact_id, old in candidates:
        v = compare(new, old)
        if _RANK[v] > _RANK[verdict]:
            verdict, match = v, fact_id
    return verdict, match
