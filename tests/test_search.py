from app.search import load_runbooks, search_runbooks


def test_reads_all_vpn_rules():
    assert len(load_runbooks("vpn")) == 4


def test_outage_rule_is_not_searched():
    results = search_runbooks("VPN is down", "vpn", top_k=10)
    assert "VPN-04" not in [r["id"] for r in results]


def test_finds_by_meaning():
    results = search_runbooks("my antivirus is blocking Thunderbird", "email")
    assert "MAIL-03" in [r["id"] for r in results]