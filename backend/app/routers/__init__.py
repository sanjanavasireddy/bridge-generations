"""
API Routers package
"""
from app.routers.auth import router as auth_router
from app.routers.users import router as users_router
from app.routers.organizations import router as organizations_router
from app.routers.letters import router as letters_router
from app.routers.matches import router as matches_router
from app.routers.campaigns import router as campaigns_router
from app.routers.moderation import router as moderation_router

__all__ = [
    "auth_router",
    "users_router", 
    "organizations_router",
    "letters_router",
    "matches_router",
    "campaigns_router",
    "moderation_router"
]
