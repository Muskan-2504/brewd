"""Staff management schemas."""
import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class StaffCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)  # bcrypt input limit


class PasswordReset(BaseModel):
    new_password: str = Field(min_length=8, max_length=72)


class StaffMember(BaseModel):
    id: uuid.UUID
    email: str
    role: str
    created_at: datetime
