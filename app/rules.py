# The software lists, same as in runbooks/software.md
STANDARD = ["firefox", "libreoffice", "thunderbird", "vlc"]
LICENSED = ["photoshop", "tableau", "autocad", "microsoft project"]


def decision(action, queue, runbook=None):
    """Pack an answer into one dictionary, so every answer looks the same."""
    return {"action": action, "queue": queue, "runbook": runbook}


def route(category, status, is_vague=False, wants_admin=False, software=None):
    """Decide what happens to a ticket. First matching rule wins."""

    # 1. Admin rights always go to the security team
    if wants_admin:
        return decision("escalate", "security", "SOFT-03")
    
    # 2. Service is down: don't make the user troubleshoot 
    if status == "outage":
        runbook = "VPN-04" if category == "vpn" else None
        return decision("escalate", "incident", runbook)


    # 3. Not enough information: ask a question
    if is_vague:
        return decision("clarify", "service_desk")

    # 4. Software requests depend on which software it is
    if category == "software":
        if software is None:                      # no name given
            return decision("clarify", "service_desk")
        name = software.lower()                   # "VLC" becomes "vlc"
        if name in LICENSED:
            return decision("escalate", "approvals", "SOFT-02")
        if name in STANDARD:
            return decision("reply", "service_desk", "SOFT-01")
        return decision("escalate", "service_desk")   # unknown: a person checks

    # 5. Everything else: reply using a runbook (search will pick which one)
    return decision("reply", "service_desk")