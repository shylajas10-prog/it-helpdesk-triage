from app.agent import handle_ticket

# The same words on two different pretend days
for day in ["normal", "vpn_outage"]:
    answer = handle_ticket("VPN won't connect", day)       # get the filled form
    print(day, "->", answer["action"], "/", answer["queue"])
    print("   evidence:", [r["id"] for r in answer["evidence"]])
    # NEW: open the "draft" box. "source" says who wrote it, "reply" is the text
    print("   draft:", answer["draft"]["source"], "-", answer["draft"]["reply"])