import json                  # reads JSON files
from pathlib import Path     # builds file paths safely

# The project folder: this file's folder (tests), then one level up
ROOT = Path(__file__).resolve().parent.parent


def test_answer_key_is_clean():
    # Open the ticket file and turn it into a Python list
    tickets = json.loads((ROOT / "data" / "tickets.json").read_text())

    # Glue all the runbook files into one long piece of text
    runbooks = "".join(p.read_text() for p in (ROOT / "runbooks").glob("*.md"))

    assert len(tickets) == 36                          # all tickets are there
    assert len({t["id"] for t in tickets}) == 36       # no ID is repeated

    for t in tickets:                                  # check them one by one
        assert t["category"] in ["vpn", "email", "software"]
        assert t["action"] in ["reply", "clarify", "escalate"]
        if t["runbook"]:                               # skip the empty ones
            assert t["runbook"] in runbooks            # the guide really exists