import json
from pathlib import Path

from flask import Flask, render_template, request

from app.agent import handle_ticket
from app.records import approve_case, recent_approvals, save_case

app = Flask(__name__)
ROOT = Path(__file__).resolve().parent.parent
SAMPLE_IDS = ["T01", "T07", "T13", "T18", "T26", "T27"]


def sample_texts():
    """Only the ticket words, never the answer key."""
    tickets = json.loads((ROOT / "data" / "tickets.json").read_text())
    return [t["text"] for t in tickets if t["id"] in SAMPLE_IDS]


def page(**extra):
    """Build the web page. 'extra' holds whatever this visit needs to show."""
    return render_template("inbox.html", samples=sample_texts(),
                           history=recent_approvals(), **extra)


@app.get("/")                              # opening the page
def home():
    return page(day="normal", text="")


@app.post("/triage")                       # pressing Triage or a sample
def triage():
    day = request.form.get("day")
    if day not in ["normal", "vpn_outage"]:
        day = "normal"
    text = request.form.get("sample") or request.form.get("text", "")
    text = text.strip()[:1000]             # limit very long input
    if not text:
        return page(day=day, text="", message="Please type a ticket first.")
    answer = handle_ticket(text, day)
    case_id = save_case(text, day, answer)
    return page(day=day, text=text, answer=answer, case_id=case_id)


@app.post("/approve")                      # pressing Approve
def approve():
    case_id = request.form.get("case_id", type=int)
    reply = request.form.get("reply", "").replace("\r\n", "\n").strip()
    if reply and approve_case(case_id, reply):
        message = "Approved and saved. Nothing was sent."
    else:
        message = "Not saved: the reply was empty or already approved."
    return page(day="normal", text="", message=message)