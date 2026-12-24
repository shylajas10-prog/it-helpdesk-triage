import json                  # reads JSON files
from pathlib import Path     # builds file paths

# Project folder: up from this file (app), then up once more
ROOT = Path(__file__).resolve().parent.parent


def get_service_status(service, day="normal"):
    """Look up whether a service is working on a given pretend day."""
    text = (ROOT / "data" / "service_status.json").read_text()  # read the file
    board = json.loads(text)                                    # text -> dictionary
    return board[day][service]     # e.g. "operational" or "outage"