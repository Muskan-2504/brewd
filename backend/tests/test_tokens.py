import uuid

import jwt as pyjwt
import pytest

from app.core.tokens import create_access_token, decode_access_token


def test_token_roundtrip():
    uid, tid = uuid.uuid4(), uuid.uuid4()
    payload = decode_access_token(create_access_token(uid, tid, "OWNER"))
    assert payload["sub"] == str(uid)
    assert payload["tid"] == str(tid)
    assert payload["role"] == "OWNER"


def test_tampered_token_is_rejected():
    token = create_access_token(uuid.uuid4(), uuid.uuid4(), "OWNER")
    with pytest.raises(pyjwt.InvalidTokenError):
        decode_access_token(token + "tampered")
