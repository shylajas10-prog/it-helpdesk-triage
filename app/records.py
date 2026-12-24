import json                    # turns lists and dictionaries into text
import sqlite3                 # a small database in one file
from datetime import datetime  # current date and time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "reviews.db"   # Git ignores .db files


def open_logbook(db_path=DB_PATH):
    """Open the database and create the table the first time."""
    con = sqlite3.connect(db_path)
    con.execute("""CREATE TABLE IF NOT EXISTS cases (
        id INTEGER PRIMARY KEY, created TEXT, ticket TEXT, day TEXT,
        action TEXT, queue TEXT, status TEXT, facts TEXT, evidence TEXT,
        ai_draft TEXT, final_reply TEXT)""")
    return con


def save_case(ticket, day, answer, db_path=DB_PATH):
    """Save what the system prepared. Returns the case number."""
    con = open_logbook(db_path)
    with con:                              # "with" saves the change
        cursor = con.execute(
            "INSERT INTO cases (created, ticket, day, action, queue, status,"
            " facts, evidence, ai_draft) VALUES (?,?,?,?,?,?,?,?,?)",   # ? = safe blanks
            (datetime.now().strftime("%d %b %H:%M"), ticket, day,
             answer["action"], answer["queue"], answer["status"],
             json.dumps(answer["facts"]), json.dumps(answer["evidence"]),
             answer["draft"]["reply"]))
    con.close()
    return cursor.lastrowid


def approve_case(case_id, final_reply, db_path=DB_PATH):
    """Record the human's final reply. A case can be approved only once."""
    con = open_logbook(db_path)
    with con:
        cursor = con.execute(
            "UPDATE cases SET final_reply = ? WHERE id = ? AND final_reply IS NULL",
            (final_reply, case_id))
    con.close()
    return cursor.rowcount == 1            # True if one row changed


def recent_approvals(limit=5, db_path=DB_PATH):
    """The last few approved cases, newest first."""
    con = open_logbook(db_path)
    rows = con.execute(
        "SELECT created, ticket, queue, ai_draft, final_reply FROM cases"
        " WHERE final_reply IS NOT NULL ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    con.close()
    return [{"time": r[0], "ticket": r[1], "queue": r[2], "edited": r[3] != r[4]}
            for r in rows]