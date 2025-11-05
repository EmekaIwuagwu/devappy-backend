"""Job Search Log model"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Text, TIMESTAMP, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.database import Base


class JobSearchLog(Base):
    """Job Search Log model"""

    __tablename__ = "job_search_logs"

    # Primary Key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Foreign Key
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # Search Details
    search_params = Column(JSONB, nullable=False)  # All search parameters
    platform = Column(String(100), nullable=False)  # linkedin, indeed, etc.

    # Results
    jobs_found = Column(Integer, default=0)
    jobs_applied = Column(Integer, default=0)

    # Status
    status = Column(String(50), default="success")  # success, failed, partial
    error_message = Column(Text, nullable=True)

    # Timestamps
    search_date = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    created_at = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="job_search_logs")

    def __repr__(self):
        return f"<JobSearchLog {self.platform} - {self.jobs_applied} applied>"
