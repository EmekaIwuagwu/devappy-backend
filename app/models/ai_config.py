"""AI Configuration model"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Boolean, TIMESTAMP, ForeignKey, Numeric, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.database import Base


class AIConfiguration(Base):
    """AI Configuration model for job search preferences"""

    __tablename__ = "ai_configurations"

    # Primary Key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Foreign Key
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # Platform Selection
    selected_platforms = Column(JSONB, nullable=False)  # Array of platform IDs

    # Primary Job Preferences (1st Choice)
    primary_job_title = Column(String(255), nullable=False)
    primary_location = Column(String(255), nullable=False)
    primary_min_salary = Column(Numeric(12, 2), nullable=True)
    primary_experience_level = Column(String(50), nullable=True)  # entry, junior, mid, senior, etc.
    primary_keywords = Column(Text, nullable=True)  # Comma-separated keywords
    primary_resume_id = Column(UUID(as_uuid=True), ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True)

    # Secondary Job Preferences (2nd Choice)
    secondary_job_title = Column(String(255), nullable=True)
    secondary_location = Column(String(255), nullable=True)
    secondary_min_salary = Column(Numeric(12, 2), nullable=True)
    secondary_experience_level = Column(String(50), nullable=True)
    secondary_keywords = Column(Text, nullable=True)
    secondary_resume_id = Column(UUID(as_uuid=True), ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True)

    # Application Settings
    application_frequency = Column(String(50), default="daily")  # daily, twice_daily, weekly
    max_applications_per_day = Column(Integer, default=10)
    auto_apply_enabled = Column(Boolean, default=True)
    email_notifications = Column(Boolean, default=True)

    # Timestamps
    created_at = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="ai_configurations")
    primary_resume = relationship("Resume", foreign_keys=[primary_resume_id])
    secondary_resume = relationship("Resume", foreign_keys=[secondary_resume_id])

    def __repr__(self):
        return f"<AIConfiguration user_id={self.user_id}>"
