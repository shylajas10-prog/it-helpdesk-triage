# IT Help Desk Triage Assistant

Employees often send short, vague tickets such as "VPN won't connect". This tool
helps a support rep handle them: it suggests which team should take the ticket
and drafts a reply.

**The support rep checks and approves every reply. The tool sends nothing and
grants no access.**

## How it works
1. **AI** reads the ticket and notes the facts
2. **Python** checks whether that service is down
3. **Python rules** decide what to do and which team gets it
4. **Search** picks the matching help guide lines
5. **AI** drafts a reply, which is checked for false promises
6. **The support rep** edits it and approves

In short: the AI reads and writes, while fixed rules make the decisions.

## Tools and sources
Python, Flask, SQLite, OpenAI (gpt-6-luna), fastembed, Docker, Render.

VPN and email guides are summarised from
[Ubuntu Desktop Help](https://help.ubuntu.com/stable/ubuntu-help/net-vpn-connect.html)
and [Thunderbird Support](https://support.mozilla.org/kb/cannot-send-messages).
Company rules, tickets and service status are fictional.

## Company policy (made up for this project)

### Where a ticket goes
The rules are checked from top to bottom. The first match wins.

| # | If the ticket... | What happens | Team |
|---|---|---|---|
| 1 | asks for admin rights or an admin password | escalate | Security |
| 2 | is about a service that is down | escalate | Incident |
| 3 | is too vague to act on | ask a question | Service desk |
| 4 | asks for licensed software | escalate | Approvals |
| 5 | asks for software not on either list | escalate | Service desk |
| 6 | is anything else | reply with steps | Service desk |

A software request that does not name the software also gets a question.

### Software
| Type | Examples | Rule |
|---|---|---|
| Standard | Firefox, LibreOffice, Thunderbird, VLC | Request through the software portal |
| Licensed | Photoshop, Tableau, AutoCAD, Microsoft Project | Manager's approval needed |
| Admin rights | | Never given by the help desk |

### Help guides
| ID | VPN |
|---|---|
| VPN-01 | Check that the internet works first |
| VPN-02 | Check the VPN connection in Ubuntu settings and switch it on |
| VPN-03 | If it fails, check the server address and login details |
| VPN-04 | During an outage, do not ask the user to change anything |

| ID | Email (Thunderbird) |
|---|---|
| MAIL-01 | Check the outgoing server settings |
| MAIL-02 | The outgoing server must match the email provider |
| MAIL-03 | After an update, check antivirus or firewall blocking |
| MAIL-04 | Re-enter the saved password, but not as a first step |

## Try it
Choose the day, pick or type a ticket, then press **Triage**.

| Ticket | Day | What you should see |
|---|---|---|
| VPN won't connect | Normal | Service desk, with steps to try |
| VPN won't connect | VPN outage | Incident team, nothing to change |
| I need Photoshop | Normal | Approvals team |
| Give me admin rights on my laptop | Normal | Security team |
| mail issue pls help | Normal | A question asking for details |

The first two use the same words. Only the service status differs.

## Test results
I wrote 36 sample tickets with the correct answer for each, then compared.
The assistant never sees those answers.

| What was measured | Score |
|---|---|
| Recognised VPN, email or software | 36/36 |
| Chose the right action and team | 35/36 |
| Showed the right guide line first | 23/29 |
| Showed the right guide line in the top two | 28/29 |
| Asked a question when one was needed | 6/7 |

## Problems I faced

**1. A security rule could be skipped (fixed).**
The outage check came before the admin check. During a software outage, a
request for admin rights would have gone to the incident team instead of security team. 
I moved the admin check to the top.

**2. Replies were safe but not helpful (fixed).**
The outage reply did not say there was an outage, so an employee might keep
changing settings. I changed the AI's instructions after reading real replies.

## Limitations

- **The scores are optimistic.** I wrote both the tickets and the rules.
  Real employees write in ways I did not think of.
- **Outages are pretend.** The status comes from a file that you switch by
  choosing the day, not from live monitoring.
- **No login.** Anyone with the link can see recently approved tickets, so do
  not type real or private information.
- **History is temporary.** The free host clears saved cases when it restarts.
- **Daily limit.** AI calls are capped to control cost. After that, response is a standard reply coded in Python.

## Run it on your computer
You need Python 3.12, Git and an OpenAI API key.
The commands are for Mac or Linux.

**1. Download the project**
```bash
git clone https://github.com/YOUR-USERNAME/it-helpdesk-triage.git
cd it-helpdesk-triage
```

**2. Make a private space for its packages, then install them**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**3. Add your key**
```bash
cp .env.example .env
```
Open `.env` and paste your key after `OPENAI_API_KEY=`. Never share this file.

**4. Start the app**
```bash
python -m flask --app app.main run --port 5001
```
Open http://127.0.0.1:5001 in your browser. The first ticket is slow because a
small search model downloads. Press Ctrl+C to stop.

**5. Optional checks**
```bash
python -m pytest                                   # tests, no key needed
DAILY_AI_LIMIT=200 python -m scripts.evaluate      # scoring, uses your key
```

