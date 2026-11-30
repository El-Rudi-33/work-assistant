"""A stand-in for Claude so the pipeline can be tested offline. It knows the sample export by heart."""
from brokerbrain.models import Extraction, Fact

ETHANOL = dict(kind="cargo_request", product="ethanol", quantity_mt=5000, load_port="Santos",
               discharge_port="Rotterdam", laycan_start="2027-01-10", laycan_end="2027-01-15",
               tank_requirements="stainless steel")
KNOWN = {
    "Hi, need abt 5,000 mt": [Fact(**ETHANOL)],
    "5k mt EtOH": [Fact(**{**ETHANOL, "product": "EtOH", "discharge_port": "Rdam", "quantity_mt": 5000})],
    "MT Nordic Aster": [Fact(kind="vessel_position", vessel_name="Nordic Aster", vessel_dwt=12500,
                             open_port="Rotterdam", open_from="2027-01-08", open_to="2027-01-10")],
    "Update on the ethanol": [Fact(**{**ETHANOL, "laycan_start": "2027-01-14", "laycan_end": "2027-01-18"})],
    "Looking for 3,000 mt": [Fact(kind="cargo_request", product="ethanol", quantity_mt=3000, load_port="Santos",
                                  discharge_port="Antwerp", laycan_start="2027-01-10", laycan_end="2027-01-20")],
}


class FakeLlm:
    def __init__(self):
        self.rewrites = 0

    def extract(self, text, received_at):
        for start, facts in KNOWN.items():
            if text.startswith(start):
                return Extraction(is_business=True, facts=facts)
        return Extraction(is_business=False, facts=[])

    def rewrite(self, fact, original):
        self.rewrites += 1
        return f"{(fact.product or fact.vessel_name).upper()} · rewritten"
