from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class LeadIn(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    message: str


class LeadRecord(BaseModel):
    id: Optional[int] = None
    name: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    company: Optional[str]
    message: str
    ai_summary: str
    classification: str  # hot | warm | cold
    created_at: str
