"""Application constants"""

from enum import Enum


class UserRole(str, Enum):
    """User role enum"""
    USER = "user"
    ADMIN = "admin"


class OAuthProvider(str, Enum):
    """OAuth provider enum"""
    GOOGLE = "google"
    GITHUB = "github"


class PlanType(str, Enum):
    """Subscription plan type enum"""
    FREE = "free"
    PRO = "pro"
    MAX = "max"


class SubscriptionStatus(str, Enum):
    """Subscription status enum"""
    ACTIVE = "active"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    TRIAL = "trial"


class ApplicationStatus(str, Enum):
    """Job application status enum"""
    SENT = "sent"
    VIEWED = "viewed"
    INTERVIEW = "interview"
    REJECTED = "rejected"
    ACCEPTED = "accepted"


class EmploymentType(str, Enum):
    """Employment type enum"""
    REMOTE = "remote"
    HYBRID = "hybrid"
    ON_SITE = "on_site"
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACT = "contract"


class ExperienceLevel(str, Enum):
    """Experience level enum"""
    ENTRY = "entry"
    JUNIOR = "junior"
    MID = "mid"
    SENIOR = "senior"
    LEAD = "lead"
    EXECUTIVE = "executive"


class JobPlatform(str, Enum):
    """Job platform enum"""
    LINKEDIN = "linkedin"
    INDEED = "indeed"
    GLASSDOOR = "glassdoor"
    MONSTER = "monster"
    NAUKRI_GULF = "naukri_gulf"
    DICE = "dice"
    CAREER_BUILDER = "career_builder"
    ANGEL_LIST = "angel_list"
    SIMPLY_HIRED = "simply_hired"
    REMOTE_CO = "remote_co"
    WE_WORK_REMOTELY = "we_work_remotely"
    STACK_OVERFLOW = "stack_overflow"
    GITHUB_JOBS = "github_jobs"
    FLEXJOBS = "flexjobs"
    ZIP_RECRUITER = "zip_recruiter"


class ApplicationFrequency(str, Enum):
    """Application frequency enum"""
    DAILY = "daily"
    TWICE_DAILY = "twice_daily"
    WEEKLY = "weekly"


class PaymentStatus(str, Enum):
    """Payment status enum"""
    PAID = "paid"
    FAILED = "failed"
    PENDING = "pending"
    REFUNDED = "refunded"


class JobSearchStatus(str, Enum):
    """Job search status enum"""
    SUCCESS = "success"
    FAILED = "failed"
    PARTIAL = "partial"


# Plan limits
PLAN_LIMITS = {
    PlanType.FREE: {
        "applications_per_month": 10,
        "resumes": 1,
        "ai_features": False,
        "priority_support": False,
        "resume_optimization": False,
    },
    PlanType.PRO: {
        "applications_per_month": 50,
        "resumes": 5,
        "ai_features": True,
        "priority_support": True,
        "resume_optimization": True,
    },
    PlanType.MAX: {
        "applications_per_month": 100,
        "resumes": 10,
        "ai_features": True,
        "priority_support": True,
        "resume_optimization": True,
        "custom_integrations": True,
        "personal_coach": True,
    },
}

# Plan pricing (in USD)
PLAN_PRICING = {
    PlanType.FREE: 0,
    PlanType.PRO: 29,
    PlanType.MAX: 99,
}

# File upload constants
MAX_RESUME_SIZE = 5 * 1024 * 1024  # 5MB
MAX_IMAGE_SIZE = 2 * 1024 * 1024  # 2MB

# Popular platforms (for UI prioritization)
POPULAR_PLATFORMS = [
    JobPlatform.LINKEDIN,
    JobPlatform.INDEED,
    JobPlatform.GLASSDOOR,
]
