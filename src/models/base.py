from datetime import datetime
from typing import Optional, List
from enum import Enum
from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class ProcessingStatus(str, Enum):
    PENDING = "pending"
    DOWNLOADED = "downloaded"
    PROCESSED = "processed"
    FAILED = "failed"

class Paper(Base):
    __tablename__ = "papers"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    url = Column(String, unique=True, index=True)
    source = Column(String)  # e.g., "Facebook", "HuggingFace", "ArXiv"
    published_date = Column(DateTime, default=datetime.utcnow)
    discovered_date = Column(DateTime, default=datetime.utcnow)
    
    # Content
    local_pdf_path = Column(String, nullable=True)
    summary = Column(Text, nullable=True)
    key_learnings = Column(Text, nullable=True)
    relevance_score = Column(Integer, default=0)
    
    # Status
    status = Column(String, default=ProcessingStatus.PENDING.value)
    error_message = Column(Text, nullable=True)

    # Relationships
    interactions = relationship("Interaction", back_populates="paper")

class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.id"))
    action = Column(String)  # "click", "open", "save", "dismiss"
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    paper = relationship("Paper", back_populates="interactions")
