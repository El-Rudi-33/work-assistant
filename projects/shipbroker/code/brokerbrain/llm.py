"""The two model calls: extract facts (triage), then rewrite them in the broker's format.

Prompts live in ../rules/*.md so they can be edited without touching code.
Not yet run against the live API: there was no key in the build environment.
"""
import json
from typing import Protocol

from . import config
from .models import EXTRACTION_SCHEMA, Extraction, Fact

FALLBACK_BETA = "server-side-fallback-2026-07-01"


class LlmRetryable(Exception):
    """Temporary failure (rate limit, network, server error): try this message again later."""


class LlmRefused(Exception):
    """The model declined, or the answer was cut off. Needs a human look."""


class Llm(Protocol):
    def extract(self, text: str, received_at: str) -> Extraction: ...
    def rewrite(self, fact: Fact, original: str) -> str: ...


def _rule(name: str) -> str:
    return (config.RULES_DIR / name).read_text(encoding="utf-8")


class ClaudeLlm:
    def __init__(self):
        import anthropic   # imported here so tests run without the package
        self._anthropic = anthropic
        self.client = anthropic.Anthropic()   # credentials come from the environment
        self.extract_system = _rule("extraction_prompt.md")
        self.rewrite_system = _rule("rewrite_prompt.md").replace("{format}", _rule("format.md"))

    def _call(self, *, model: str, effort: str, system: str, user: str, schema: dict | None = None) -> str:
        output_config: dict = {"effort": effort}
        if schema is not None:
            output_config["format"] = {"type": "json_schema", "schema": schema}
        a = self._anthropic
        try:
            response = self.client.beta.messages.create(
                model=model,
                max_tokens=16000,
                # If a safety classifier declines (chemical names can trip one), the API
                # re-runs the request on a fallback model inside the same call.
                betas=[FALLBACK_BETA],
                fallbacks="default",
                cache_control={"type": "ephemeral"},   # the system prompt is identical on every call
                system=system,
                messages=[{"role": "user", "content": user}],
                output_config=output_config,
            )
        except a.RateLimitError as e:
            raise LlmRetryable(f"rate limited: {e}") from e
        except a.APIConnectionError as e:
            raise LlmRetryable(f"network: {e}") from e
        except a.APIStatusError as e:
            if e.status_code >= 500:
                raise LlmRetryable(f"server error {e.status_code}") from e
            raise
        if response.stop_reason in ("refusal", "max_tokens"):
            raise LlmRefused(response.stop_reason)
        return next(b.text for b in response.content if b.type == "text")

    def extract(self, text: str, received_at: str) -> Extraction:
        user = (f"Message received on {received_at[:10]}.\n\n<message>\n{text}\n</message>")
        raw = self._call(model=config.EXTRACT_MODEL, effort=config.EXTRACT_EFFORT,
                         system=self.extract_system, user=user, schema=EXTRACTION_SCHEMA)
        return Extraction.model_validate(json.loads(raw))

    def rewrite(self, fact: Fact, original: str) -> str:
        user = ("<facts>\n" + fact.model_dump_json(exclude_none=True, indent=1) + "\n</facts>\n\n"
                "<original_message>\n" + original + "\n</original_message>")
        return self._call(model=config.REWRITE_MODEL, effort=config.REWRITE_EFFORT,
                          system=self.rewrite_system, user=user).strip()
