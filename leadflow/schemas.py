from typing import Literal, Optional
from pydantic import BaseModel, Field, EmailStr, ConfigDict

LeadStatus = Literal["New", "Qualifying", "Scored", "Follow-up Sent",
                     "Handed Over", "Closed", "Opted-out"]

class LeadInput(BaseModel):
    source: Literal["instagram", "website"]
    external_id: Optional[str] = None
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    message: str = Field(min_length=1, max_length=5000)
    received_at: Optional[str] = None

class Qualification(BaseModel):
    need: Optional[str] = None
    budget: Optional[str] = None
    timeline: Optional[str] = None
    decision_maker: Optional[bool] = None
    company: Optional[str] = None
    location: Optional[str] = None
    contact: Optional[str] = None
    intent_signals: list[str] = Field(default_factory=list)
    missing_critical: list[str] = Field(default_factory=list)
    sensitive: bool = False
    opt_out: bool = False
    complaint_or_legal: bool = False

class ScoreResult(BaseModel):
    label: Literal["Hot", "Warm", "Cold"]
    score: int = Field(ge=0, le=100)
    reason: str
    confidence: float = Field(ge=0, le=1)
    signals: list[str] = Field(default_factory=list)

class NormalizedLead(BaseModel):
    source: str
    external_id: Optional[str] = None
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    message: str
    received_at: Optional[str] = None

class AgentOutput(BaseModel):
    qualification: Qualification
    score: ScoreResult
