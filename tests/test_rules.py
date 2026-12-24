from app.rules import route            # the rules we want to test
from app.tools import get_service_status


def test_outage_wins_even_if_vague():
    assert route("vpn", "outage", is_vague=True)["queue"] == "incident"


def test_vague_ticket_gets_a_question():
    assert route("email", "operational", is_vague=True)["action"] == "clarify"


def test_admin_goes_to_security():
    assert route("software", "operational", wants_admin=True)["queue"] == "security"


def test_licensed_needs_approval_and_standard_does_not():
    assert route("software", "operational", software="Tableau")["queue"] == "approvals"
    assert route("software", "operational", software="VLC")["action"] == "reply"


def test_status_board():
    assert get_service_status("vpn", "vpn_outage") == "outage"
    assert get_service_status("email", "vpn_outage") == "operational"