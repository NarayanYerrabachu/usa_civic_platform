"""Pydantic schemas (API contracts)."""
from datetime import datetime
from typing import List, Optional, Any
from pydantic import BaseModel, Field


class RepresentativeOut(BaseModel):
    id: int
    name: str
    party: str
    level: str
    office: str
    state: str
    state_name: str
    district: Optional[str] = None
    photo_url: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    term_end: Optional[str] = None
    committees: List[str] = []
    bio: Optional[str] = None
    voting_record: List[Any] = []

    class Config:
        from_attributes = True


class LookupResult(BaseModel):
    zip_code: str
    city: str
    state: str
    state_name: str
    house_district: str
    federal: List[RepresentativeOut]
    state_level: List[RepresentativeOut]


class FeedbackIn(BaseModel):
    author: str = Field(default="Anonymous", max_length=80)
    rating: Optional[int] = Field(default=None, ge=1, le=5)
    text: Optional[str] = Field(default=None, max_length=2000)


class FeedbackOut(BaseModel):
    id: int
    author: str
    rating: Optional[int]
    text: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class FeedbackSummary(BaseModel):
    average_rating: float
    count: int
    items: List[FeedbackOut]


class CandidateOut(BaseModel):
    id: int
    name: str
    party: str
    incumbent: bool
    photo_url: Optional[str] = None
    website: Optional[str] = None
    platform: Optional[str] = None
    bio: Optional[str] = None

    class Config:
        from_attributes = True


class SeatOut(BaseModel):
    id: int
    office: str
    state: str
    district: Optional[str]
    candidates: List[CandidateOut]

    class Config:
        from_attributes = True


class ElectionOut(BaseModel):
    id: int
    name: str
    election_date: str
    active: bool
    days_until: int
    seats: List[SeatOut]

    class Config:
        from_attributes = True


class CommentIn(BaseModel):
    author: str = Field(default="Anonymous", max_length=80)
    text: str = Field(min_length=1, max_length=2000)


class CommentOut(BaseModel):
    id: int
    author: str
    text: str
    created_at: datetime

    class Config:
        from_attributes = True


class QuestionIn(BaseModel):
    author: str = Field(default="Anonymous", max_length=80)
    text: str = Field(min_length=1, max_length=2000)


class QuestionOut(BaseModel):
    id: int
    author: str
    text: str
    created_at: datetime
    comments: List[CommentOut] = []

    class Config:
        from_attributes = True


# ----- AI request bodies -----
class DraftRequest(BaseModel):
    representative_id: int
    topic: str                      # healthcare | taxes | infrastructure | education | other
    stance: str = ""                # what the citizen wants to say
    tone: str = "respectful"        # respectful | urgent | supportive
    citizen_name: str = "A constituent"


class AITextOut(BaseModel):
    text: str
    provider: str
