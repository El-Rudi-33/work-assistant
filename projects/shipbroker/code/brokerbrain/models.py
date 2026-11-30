"""Shapes shared by the model call, the duplicate check and the database."""
from typing import Literal, Optional
from pydantic import BaseModel

Kind = Literal["cargo_request", "vessel_position", "market_info", "other"]


class Fact(BaseModel):
    """One piece of business information. A field the message does not state stays None."""
    kind: Kind
    product: Optional[str] = None
    quantity_mt: Optional[float] = None
    load_port: Optional[str] = None
    discharge_port: Optional[str] = None
    laycan_start: Optional[str] = None   # ISO date
    laycan_end: Optional[str] = None
    vessel_name: Optional[str] = None
    vessel_dwt: Optional[float] = None
    open_port: Optional[str] = None
    open_from: Optional[str] = None      # ISO date
    open_to: Optional[str] = None
    tank_requirements: Optional[str] = None
    counterparty: Optional[str] = None
    notes: Optional[str] = None


class Extraction(BaseModel):
    is_business: bool        # False for greetings, chit-chat, logistics of the call itself
    facts: list[Fact]


def _nullable(t: str) -> dict:
    return {"type": [t, "null"]}


# Hand-written so every field is required and nullable, as structured outputs expect.
EXTRACTION_SCHEMA = {
    "type": "object",
    "properties": {
        "is_business": {"type": "boolean"},
        "facts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "kind": {"type": "string", "enum": ["cargo_request", "vessel_position", "market_info", "other"]},
                    **{k: _nullable("string") for k in (
                        "product", "load_port", "discharge_port", "laycan_start", "laycan_end", "vessel_name",
                        "open_port", "open_from", "open_to", "tank_requirements", "counterparty", "notes")},
                    "quantity_mt": _nullable("number"),
                    "vessel_dwt": _nullable("number"),
                },
                "required": list(Fact.model_fields),
                "additionalProperties": False,
            },
        },
    },
    "required": ["is_business", "facts"],
    "additionalProperties": False,
}
