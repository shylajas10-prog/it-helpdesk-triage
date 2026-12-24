from app.draft import is_safe


def test_blocks_false_promises():
    assert is_safe("Please check your VPN settings.")
    assert not is_safe("Your access has been granted.")
    assert not is_safe("")