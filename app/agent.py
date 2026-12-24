from app.draft import SAFE, write_draft        # NEW: the reply writer
from app.extract import read_ticket
from app.rules import route
from app.search import load_runbooks, search_runbooks
from app.tools import get_service_status


def handle_ticket(text, day="normal"):
    facts = read_ticket(text)                              # step 1: AI reads
    if facts is None:                                      # no AI: give to a person
        return {"action": "escalate", "queue": "service_desk",
                "facts": None, "status": None, "evidence": [],
                # NEW box: use the safe standard letter
                "draft": {"reply": SAFE["escalate"], "source": "template"}}

    category = facts["category"]
    status = get_service_status(category, day)             # step 2: notice board
    result = route(category, status, facts["is_vague"],    # step 3: rules decide
                   facts["wants_admin"], facts["software"])

    evidence = []                                          # step 4: find the guide
    if result["runbook"]:                                  # rules already chose one
        evidence = [r for r in load_runbooks(category) if r["id"] == result["runbook"]]
    elif result["action"] == "reply":                      # otherwise search
        evidence = search_runbooks(text, category)

    return {"action": result["action"], "queue": result["queue"],
            "facts": facts, "status": status, "evidence": evidence,
            # NEW box: step 5, write the reply
            "draft": write_draft(text, result["action"], result["queue"], evidence)}