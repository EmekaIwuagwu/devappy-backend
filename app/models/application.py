"""Application model"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, TIMESTAMP, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


class Application(Base):
    """Job Application model"""

    __tablename__ = "applications"

    # Primary Key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Foreign Keys
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    resume_id = Column(UUID(as_uuid=True), ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True)

    # Job Information
    company_name = Column(String(255), nullable=False)
    position_title = Column(String(255), nullable=False)
    job_platform = Column(String(100), nullable=False)  # linkedin, indeed, etc.
    job_url = Column(String(500), nullable=True)
    location = Column(String(255), nullable=True)
    salary_range = Column(String(100), nullable=True)
    employment_type = Column(String(50), nullable=True)  # remote, hybrid, on_site

    # Application Details
    status = Column(String(50), default="sent")  # sent, viewed, interview, rejected, accepted
    cover_letter = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)

    # Timestamps
    applied_at = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    status_updated_at = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="applications")
    resume = relationship("Resume", back_populates="applications")

    def __repr__(self):
        return f"<Application {self.position_title} at {self.company_name}>"
