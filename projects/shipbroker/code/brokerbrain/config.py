"""Everything a human is likely to tune lives here or in ../rules/*.md."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES_DIR = ROOT / "rules"
DB_PATH = Path(os.environ.get("BROKERBRAIN_DB", ROOT / "data" / "brokerbrain.db"))

# --- Models -----------------------------------------------------------------
# Triage and fact extraction decide what the broker will or will not see.
EXTRACT_MODEL = os.environ.get("BROKERBRAIN_EXTRACT_MODEL", "claude-opus-5-5")
EXTRACT_EFFORT = "medium"
# Rewriting facts into the broker's format is a simpler job.
REWRITE_MODEL = os.environ.get("BROKERBRAIN_REWRITE_MODEL", "claude-sonnet-5-5")
REWRITE_EFFORT = "low"

# --- Duplicate rules --------------------------------------------------------
DEDUPE_LOOKBACK_DAYS = 21        # older facts are never compared
QUANTITY_TOLERANCE = 0.10        # 5,000 vs 5,300 mt counts as the same quantity
# Spelling variants mapped to one name before comparing. Extend freely.
PRODUCT_ALIASES = {"etoh": "ethanol", "ethyl alcohol": "ethanol", "meoh": "methanol"}
PORT_ALIASES = {"rdam": "rotterdam", "rtm": "rotterdam", "antw": "antwerp", "hou": "houston"}

# --- Phone numbers (E.164). Set in the environment on the server. -----------
BROKER_NUMBER = os.environ.get("BROKERBRAIN_BROKER_NUMBER", "")   # his business number (coexistence)
ROBOT_NUMBER = os.environ.get("BROKERBRAIN_ROBOT_NUMBER", "")     # the second, API-only number

# --- Telnyx webhook ---------------------------------------------------------
TELNYX_PUBLIC_KEY = os.environ.get("TELNYX_PUBLIC_KEY", "")       # base64, from the Telnyx portal
WEBHOOK_MAX_AGE_SECONDS = 300
SERVICE_WINDOW_HOURS = 24        # WhatsApp: free-form replies only within 24 h of his last message to the robot

MAX_ATTEMPTS = 5                 # per message, before it is parked as "error"
