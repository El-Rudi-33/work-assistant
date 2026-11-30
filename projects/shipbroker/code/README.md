# Broker Brain — code

WhatsApp messages in, deduplicated and rewritten messages out, for one ship broker (liquid chemicals).
Temporary home: this folder moves to a private build repo (hub task SHB-014). Plan: `../plan.md`.

```
Telnyx webhook ──▶ receiver.py ──▶ messages (SQLite, raw) ──▶ pipeline.py ──▶ outbox ──▶ sender.py ──▶ broker
WhatsApp export ─▶ export_import.py ─┘                         │  llm.py: extract (Opus), rewrite (Sonnet)
                                                               └─ dedupe.py: new / update / same / possible duplicate
```

## Run

```
pip install -r requirements.txt
python -m pytest                                   # offline, uses tests/fake_llm.py
python -m brokerbrain import samples/export.txt --me "Oscar"
python -m brokerbrain process                      # needs ANTHROPIC_API_KEY
python -m brokerbrain outbox
python -m brokerbrain report
python -m brokerbrain serve --port 8080            # needs TELNYX_PUBLIC_KEY
```

The database is `data/brokerbrain.db` (git-ignored). Real messages never go in git.

## Where to change what

| To change | Edit |
|---|---|
| The broker's message format and its examples | `rules/format.md` |
| How the rewrite is instructed | `rules/rewrite_prompt.md` |
| What counts as business, which fields are extracted, date conventions | `rules/extraction_prompt.md`; a new field also needs `brokerbrain/models.py` (`Fact` and `EXTRACTION_SCHEMA`) |
| When two facts are the same, an update, or a possible duplicate | `brokerbrain/dedupe.py` (`compare`) |
| Tolerances, look-back window, product and port spellings, models, effort | `brokerbrain/config.py` |
| The "UPDATE" / "POSSIBLE DUPLICATE" headers | `PREFIX` in `brokerbrain/pipeline.py` |

After any rule change: `python -m pytest`. Add a test for the case that prompted the change.

## Not done yet

- `ClaudeLlm` has never been run against the live API (no key in the build environment).
- `TelnyxSender` is a stub; inbound field paths in `receiver.py` are inferred from Telnyx's echo example.
- Attachments (images, PDFs, voice notes) are stored as empty messages and skipped.
- No eval set on real messages; `rules/format.md` is an invented placeholder.
- No deployment files (service unit, HTTPS front, backups).
