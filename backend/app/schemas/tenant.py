"""Tenant configuration schemas."""
from pydantic import BaseModel, Field


class LoyaltyConfigResponse(BaseModel):
    stamps_required: int
    reward_description: str


class LoyaltyConfigUpdate(BaseModel):
    stamps_required: int = Field(ge=1, le=100)
    reward_description: str = Field(min_length=1, max_length=200)
