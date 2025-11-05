"""Resume model"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, Integer, Text, TIMESTAMP, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


class Resume(Base):
    """Resume model"""

    __tablename__ = "resumes"

    # Primary Key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Foreign Key
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # File Information
    filename = Column(String(255), nullable=False)
    file_url = Column(String(500), nullable=False)  # Cloudinary URL
    file_type = Column(String(50), nullable=False)  # pdf, doc, docx
    file_size = Column(Integer, nullable=False)  # Size in bytes

    # Metadata
    is_default = Column(Boolean, default=False)
    extracted_text = Column(Text, nullable=True)  # Extracted text for AI processing
    upload_count = Column(Integer, default=0)  # Number of times used in applications

    # Timestamps
    uploaded_at = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    last_used_at = Column(TIMESTAMP, nullable=True)

    # Relationships
    user = relationship("User", back_populates="resumes")
    applications = relationship("Application", back_populates="resume")

    def __repr__(self):
        return f"<Resume {self.filename}>"
