"""Scan, card, and redemption schemas."""
from pydantic import BaseModel, Field


class ScanRequest(BaseModel):
    # Optional: the server issues a token on first scan if none is supplied.
    anon_token: str | None = Field(default=None, max_length=64)


class CardState(BaseModel):
    anon_token: str
    stamps: int
    stamps_required: int
    reward_available: bool
    reward_description: str


class ScanResponse(CardState):
    # False when a repeat scan inside the cooldown window earned no stamp.
    earned: bool


class RedeemRequest(BaseModel):
    anon_token: str = Field(min_length=1, max_length=64)
