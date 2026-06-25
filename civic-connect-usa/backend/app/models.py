"""ORM models for Civic Connect USA."""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, Boolean, DateTime, ForeignKey, JSON
)
from sqlalchemy.orm import relationship
from .database import Base


class Representative(Base):
    __tablename__ = "representatives"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    party = Column(String, nullable=False)          # Democratic / Republican / Independent / Libertarian / Green
    level = Column(String, nullable=False)          # federal | state
    office = Column(String, nullable=False)         # US Senate | US House | State Senate | State House
    state = Column(String, nullable=False)          # two-letter code
    state_name = Column(String, nullable=False)
    district = Column(String, nullable=True)        # e.g. "NY-12" or "SD-27"; null for senators
    photo_url = Column(String, nullable=True)
    address = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    website = Column(String, nullable=True)
    term_end = Column(String, nullable=True)        # ISO date string
    committees = Column(JSON, default=list)
    bio = Column(Text, nullable=True)
    voting_record = Column(JSON, default=list)      # [{bill, position, date, summary}]


class ZipMapping(Base):
    __tablename__ = "zip_mappings"

    zip_code = Column(String, primary_key=True, index=True)
    city = Column(String, nullable=False)
    state = Column(String, nullable=False)
    state_name = Column(String, nullable=False)
    house_district = Column(String, nullable=False)     # federal congressional district
    state_senate_district = Column(String, nullable=False)
    state_house_district = Column(String, nullable=False)


class Election(Base):
    __tablename__ = "elections"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    election_date = Column(String, nullable=False)   # ISO date
    active = Column(Boolean, default=False)
    seats = relationship("Seat", back_populates="election", cascade="all, delete-orphan")


class Seat(Base):
    __tablename__ = "seats"

    id = Column(Integer, primary_key=True, index=True)
    election_id = Column(Integer, ForeignKey("elections.id"))
    office = Column(String, nullable=False)
    state = Column(String, nullable=False)
    district = Column(String, nullable=True)
    election = relationship("Election", back_populates="seats")
    candidates = relationship("Candidate", back_populates="seat", cascade="all, delete-orphan")


class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    seat_id = Column(Integer, ForeignKey("seats.id"))
    name = Column(String, nullable=False)
    party = Column(String, nullable=False)
    incumbent = Column(Boolean, default=False)
    photo_url = Column(String, nullable=True)
    website = Column(String, nullable=True)
    platform = Column(Text, nullable=True)           # platform summary
    bio = Column(Text, nullable=True)
    seat = relationship("Seat", back_populates="candidates")


class Feedback(Base):
    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True, index=True)
    target_type = Column(String, nullable=False)     # representative | candidate
    target_id = Column(Integer, nullable=False)
    author = Column(String, nullable=False, default="Anonymous")
    rating = Column(Integer, nullable=True)          # 1-5, optional
    text = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"))
    author = Column(String, nullable=False, default="Anonymous")
    text = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    comments = relationship("Comment", back_populates="question", cascade="all, delete-orphan")


class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    question_id = Column(Integer, ForeignKey("questions.id"))
    author = Column(String, nullable=False, default="Anonymous")
    text = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    question = relationship("Question", back_populates="comments")
