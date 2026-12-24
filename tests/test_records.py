from app.records import approve_case, recent_approvals, save_case


def test_approve_only_once(tmp_path):              # tmp_path = a throwaway folder
    db = tmp_path / "test.db"
    answer = {"action": "reply", "queue": "service_desk", "status": "operational",
              "facts": {}, "evidence": [], "draft": {"reply": "Hello"}}
    case_id = save_case("test ticket", "normal", answer, db)

    assert approve_case(case_id, "Hello, edited", db)
    assert not approve_case(case_id, "again", db)          # second time refused
    assert recent_approvals(db_path=db)[0]["edited"]