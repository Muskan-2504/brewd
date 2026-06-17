from app.core.passwords import hash_password, verify_password


def test_hash_and_verify():
    h = hash_password("s3cret-pw")
    assert h != "s3cret-pw"
    assert verify_password("s3cret-pw", h)
    assert not verify_password("wrong-pw", h)


def test_hashes_are_salted():
    assert hash_password("same") != hash_password("same")


def test_verify_rejects_garbage_hash():
    assert verify_password("whatever", "not-a-bcrypt-hash") is False
