"""User model"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, Integer, Text, TIMESTAMP, Numeric
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.database import Base


class User(Base):
    """User model"""

    __tablename__ = "users"

    # Primary Key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Authentication
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=True)  # Nullable for OAuth users
    email_verified = Column(Boolean, default=False)

    # OAuth
    oauth_provider = Column(String(50), nullable=True)  # google, github
    oauth_id = Column(String(255), nullable=True)

    # Personal Information
    full_name = Column(String(255), nullable=False)
    phone = Column(String(50), nullable=True)
    location = Column(String(255), nullable=True)  # City, State, Country
    linkedin_url = Column(String(500), nullable=True)
    github_url = Column(String(500), nullable=True)
    portfolio_url = Column(String(500), nullable=True)
    profile_photo_url = Column(String(500), nullable=True)

    # Professional Information
    current_role = Column(String(255), nullable=True)
    years_of_experience = Column(Integer, nullable=True)
    preferred_job_type = Column(String(100), nullable=True)  # Full-time, Part-time, Contract, Remote
    salary_expectations = Column(Numeric(12, 2), nullable=True)
    professional_bio = Column(Text, nullable=True)
    skills = Column(JSONB, nullable=True)  # Array of strings

    # Account Status
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)

    # Timestamps
    created_at = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    last_login = Column(TIMESTAMP, nullable=True)

    # Relationships
    resumes = relationship("Resume", back_populates="user", cascade="all, delete-orphan")
    ai_configurations = relationship("AIConfiguration", back_populates="user", cascade="all, delete-orphan")
    applications = relationship("Application", back_populates="user", cascade="all, delete-orphan")
    subscriptions = relationship("Subscription", back_populates="user", cascade="all, delete-orphan")
    billing_history = relationship("BillingHistory", back_populates="user", cascade="all, delete-orphan")
    payment_methods = relationship("PaymentMethod", back_populates="user", cascade="all, delete-orphan")
    job_search_logs = relationship("JobSearchLog", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User {self.email}>"
