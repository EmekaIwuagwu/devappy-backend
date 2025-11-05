"""Main API router"""

from fastapi import APIRouter
from app.api.v1.endpoints import auth, users, resumes, ai_config, applications, dashboard, subscriptions

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(resumes.router, prefix="/resumes", tags=["Resumes"])
api_router.include_router(ai_config.router, prefix="/ai-config", tags=["AI Configuration"])
api_router.include_router(applications.router, prefix="/applications", tags=["Applications"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
api_router.include_router(subscriptions.router, prefix="/subscriptions", tags=["Subscriptions"])
