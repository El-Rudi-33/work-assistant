import base64
import json
import sys
import time
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

sys.path.insert(0, str(Path(__file__).parent))
from fake_llm import ETHANOL, FakeLlm   # noqa: E402

from brokerbrain import config, db, export_import, pipeline, receiver, sender   # noqa: E402
from brokerbrain.dedupe import compare   # noqa: E402
from brokerbrain.models import EXTRACTION_SCHEMA, Fact   # noqa: E402

SAMPLE = Path(__file__).parent.parent / "samples" / "export.txt"


def cargo(**over):
    return Fact(**{**ETHANOL, **over})


# --- duplicate rules ---------------------------------------------------------
def test_same_cargo_worded_differently_is_a_duplicate():
    assert compare(cargo(product="EtOH", discharge_port="Rdam", quantity_mt=5200), cargo()) == "same"

def test_changed_dates_or_quantity_is_an_update():
    assert compare(cargo(laycan_start="2027-01-20", laycan_end="2027-01-25"), cargo()) == "update"
    assert compare(cargo(quantity_mt=8000), cargo()) == "update"

def test_partial_match_is_flagged_not_suppressed():
    assert compare(cargo(discharge_port="Antwerp", quantity_mt=3000), cargo()) == "possible_duplicate"

def test_missing_fields_never_make_a_duplicate():
    assert compare(cargo(load_port=None), cargo(load_port=None)) != "same"

def test_different_product_is_new():
    assert compare(cargo(product="methanol"), cargo()) == "new"

def test_vessel_same_and_moved():
    v = Fact(kind="vessel_position", vessel_name="Nordic Aster", open_port="Rotterdam", open_from="2027-01-08")
    assert compare(v.model_copy(update={"vessel_name": "NORDIC ASTER"}), v) == "same"
    assert compare(v.model_copy(update={"open_port": "Antwerp"}), v) == "update"


# --- export import and the whole pipeline -----------------------------------
def test_export_parser_handles_both_formats_and_multiline():
    msgs = export_import.parse(SAMPLE.read_text() + "09/12/2026, 08:00 - Android Guy: hello\n")
    assert len(msgs) == 8
    assert "last 3 clean" in msgs[3]["body"]
    assert msgs[-1]["name"] == "Android Guy"

def test_pipeline_on_sample_export():
    con = db.connect(":memory:")
    assert export_import.import_file(con, str(SAMPLE), me="Oscar") == 7
    assert export_import.import_file(con, str(SAMPLE), me="Oscar") == 0      # importing twice adds nothing
    llm = FakeLlm()
    assert pipeline.run(con, llm) == 6                                       # Oscar's own line is skipped
    labels = [r["label"] for r in con.execute("SELECT label FROM outbox ORDER BY id")]
    assert labels == ["new", "new", "update", "possible_duplicate"]
    assert llm.rewrites == 4                                                 # the duplicate cost no rewrite
    texts = [r["text"] for r in con.execute("SELECT text FROM outbox ORDER BY id")]
    assert texts[2].startswith("UPDATE\n") and texts[3].startswith("POSSIBLE DUPLICATE\n")
    # "also received from": the first ethanol fact has two sources
    assert [r["sender_name"] for r in con.execute(
        "SELECT sender_name FROM fact_sources WHERE fact_id = 1 ORDER BY message_id")] == ["Marco Agrimar", "Broker B"]
    rep = pipeline.report(con, "2026-12-08")
    assert rep["received"] == 6 and rep["errors"] == 0
    decisions = {r["sender_name"]: r["decision"] for r in con.execute(
        "SELECT sender_name, decision FROM messages WHERE body LIKE 'thanks%' OR body LIKE '5k mt%'")}
    assert decisions["Broker B"].startswith("suppressed") and decisions["Marco Agrimar"].startswith("ignored")

def test_retryable_failure_keeps_the_message_for_later():
    from brokerbrain.llm import LlmRetryable
    class Down(FakeLlm):
        def extract(self, text, received_at):
            raise LlmRetryable("rate limited")
    con = db.connect(":memory:")
    export_import.import_file(con, str(SAMPLE), me="Oscar")
    pipeline.run(con, Down())
    row = con.execute("SELECT status, attempts FROM messages WHERE direction='inbound' ORDER BY id").fetchone()
    assert (row["status"], row["attempts"]) == ("new", 1)
    assert con.execute("SELECT COUNT(*) FROM facts").fetchone()[0] == 0


# --- webhook receiver ---------------------------------------------------------
def _event(kind="message.received", wamid="wamid.1", text="Need 2k mt methanol", to="+41000000001", origin=None):
    return {"data": {"event_type": kind, "id": "evt", "payload": {
        "id": "tx-1", "from": {"phone_number": "+5511999"}, "to": to, "origin": origin,
        "body": {"foreign_id": wamid, "timestamp": "1796700000", "type": "text", "text": {"body": text}}}}}

def test_signature_check():
    key = Ed25519PrivateKey.generate()
    pub = base64.b64encode(key.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw)).decode()
    raw, ts = json.dumps(_event()).encode(), str(int(time.time()))
    sig = base64.b64encode(key.sign(ts.encode() + b"|" + raw)).decode()
    assert receiver.verify(raw, sig, ts, pub)
    assert not receiver.verify(raw + b" ", sig, ts, pub)                     # body tampered
    assert not receiver.verify(raw, sig, str(int(ts) - 3600), pub)           # too old
    assert not receiver.verify(raw, "garbage", ts, pub)

def test_receiver_stores_once_and_survives_an_empty_first_copy():
    con = db.connect(":memory:")
    assert receiver.handle_event(con, _event(text="")) == "stored"           # empty first copy (error 131060 case)
    assert db.next_message(con) is None                                      # nothing to process yet
    assert receiver.handle_event(con, _event()) == "stored"                  # same id, real content: kept
    assert receiver.handle_event(con, _event()) == "duplicate delivery ignored"
    assert db.next_message(con)["body"] == "Need 2k mt methanol"
    assert receiver.handle_event(con, _event("message.echo", wamid="wamid.2")) == "stored"
    assert con.execute("SELECT status FROM messages WHERE provider_id='wamid.2'").fetchone()[0] == "skipped"

def test_message_to_the_robot_opens_the_window(monkeypatch):
    monkeypatch.setattr(config, "ROBOT_NUMBER", "+41000000009")
    con = db.connect(":memory:")
    assert not sender.window_open(con)
    assert receiver.handle_event(con, _event(to="+41000000009")) == "robot window refreshed"
    from datetime import datetime, timedelta, timezone
    t0 = datetime.fromtimestamp(1796700000, timezone.utc)
    assert sender.window_open(con, t0 + timedelta(hours=23))
    assert not sender.window_open(con, t0 + timedelta(hours=25))
    assert con.execute("SELECT COUNT(*) FROM messages").fetchone()[0] == 0


def test_schema_lists_every_fact_field():
    item = EXTRACTION_SCHEMA["properties"]["facts"]["items"]
    assert set(item["properties"]) == set(Fact.model_fields) == set(item["required"])
