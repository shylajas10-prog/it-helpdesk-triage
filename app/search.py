import re                              
from pathlib import Path               

import numpy as np                     
from fastembed import TextEmbedding    

ROOT = Path(__file__).resolve().parent.parent
model = None                           # loaded only when first needed


def load_runbooks(category):
    """Read one runbook file, e.g. 'vpn', into a list of rules."""
    text = (ROOT / "runbooks" / f"{category}.md").read_text()
    # Pick lines shaped like "- VPN-01: some advice"
    found = re.findall(r"^- ([A-Z]+-\d+): (.+)$", text, re.MULTILINE)
    return [{"id": rule_id, "text": advice} for rule_id, advice in found]


def search_runbooks(query, category, top_k=2):
    """Return the rules closest in meaning to the ticket."""
    global model
    if model is None:                  # load once, then reuse
        model = TextEmbedding("BAAI/bge-small-en-v1.5")

    # VPN-04 is the outage rule. Python handles that, so search skips it
    rules = [r for r in load_runbooks(category) if r["id"] != "VPN-04"]

    # Turn the ticket and every rule into lists of numbers
    vectors = list(model.embed([query] + [r["text"] for r in rules]))
    ticket, others = vectors[0], vectors[1:]

    for rule, v in zip(rules, others):
        # Similarity score: higher means closer in meaning
        rule["score"] = float(np.dot(ticket, v) / (np.linalg.norm(ticket) * np.linalg.norm(v)))

    rules.sort(key=lambda r: r["score"], reverse=True)    # best first
    return rules[:top_k]                                  # keep the top ones