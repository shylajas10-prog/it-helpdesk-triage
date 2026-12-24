import json
from pathlib import Path

from app.agent import handle_ticket

ROOT = Path(__file__).resolve().parent.parent
tickets = json.loads((ROOT / "data" / "tickets.json").read_text())

# Counters, all starting at zero
category_ok = route_ok = runbook_first = runbook_top2 = has_runbook = 0
asked = should_ask = asked_rightly = templates = 0

for t in tickets:
    answer = handle_ticket(t["text"], t["day"])          # the assistant takes the question
    category = answer["facts"]["category"] if answer["facts"] else None
    ids = [r["id"] for r in answer["evidence"]]          # guide lines it used

    good_category = category == t["category"]            # True or False
    good_route = answer["action"] == t["action"] and answer["queue"] == t["queue"]
    category_ok += good_category                         # True counts as 1
    route_ok += good_route

    good_runbook = True
    if t["runbook"]:                                     # only if the key names one
        has_runbook += 1
        good_runbook = t["runbook"] in ids
        runbook_top2 += good_runbook
        runbook_first += ids[:1] == [t["runbook"]]       # was it the first one?

    asked += answer["action"] == "clarify"
    should_ask += t["action"] == "clarify"
    asked_rightly += answer["action"] == "clarify" and t["action"] == "clarify"
    templates += answer["draft"]["source"] == "template"

    if answer["action"] == "clarify":                    # read these yourself
        print(t["id"], "question:", answer["draft"]["reply"])

    if not (good_category and good_route and good_runbook):     # show every mistake
        print("MISS", t["id"], t["text"])
        print("     expected:", t["category"], t["action"], t["queue"], t["runbook"])
        print("     got     :", category, answer["action"], answer["queue"], ids)

total = len(tickets)
print()
print(f"Category correct:        {category_ok}/{total}")
print(f"Route correct:           {route_ok}/{total}")
print(f"Right guide, first pick: {runbook_first}/{has_runbook}")
print(f"Right guide, in top 2:   {runbook_top2}/{has_runbook}")
print(f"Questions that were needed: {asked_rightly}/{asked} asked")
print(f"Needed questions asked:     {asked_rightly}/{should_ask}")
print(f"Safe template used instead of AI: {templates}/{total}")