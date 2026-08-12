from datetime import datetime

from pydantic import BaseModel, ConfigDict


class VerificationResultRead(BaseModel):
    id: str
    citation_id: str
    status: str
    reason: str | None
    checked_at: datetime

    model_config = ConfigDict(from_attributes=True)


class VerificationRunRead(BaseModel):
    results: list[VerificationResultRead]

