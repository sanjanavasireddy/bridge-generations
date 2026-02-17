"""
BridgeGenerations API - Main Application
Connecting generations through letters of love
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import logging
import os

from app.config import settings
from app.database import init_db
from app.routers import (
    auth_router,
    users_router,
    organizations_router,
    letters_router,
    matches_router,
    campaigns_router,
    moderation_router
)

# Configure logging
logging.basicConfig(
    level=logging.INFO if settings.DEBUG else logging.WARNING,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler.
    Runs on startup and shutdown.
    """
    # Startup
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    
    # Initialize database tables
    try:
        init_db()
        logger.info("Database tables initialized")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    description="""
    🌉 BridgeGenerations API
    
    Connecting elderly people in old-age homes with children in orphanages
    through letters, stories, and voice notes.
    
    **Core Mission**: Enable emotional connection, storytelling, and mutual 
    support between generations in a safe, ethical, and joyful way.
    
    ## Features
    - 📝 Letter exchange with moderation
    - 🎤 Voice notes for elderly users
    - 🎨 Drawing and handwritten letter uploads
    - 🤝 Organization matching
    - 🎉 Themed campaigns (festivals, events)
    - 👥 Role-based access (admin, volunteer, elderly, child)
    - ♿ Accessibility-first design
    
    ## Safety First
    - All content is moderated before delivery
    - No personal contact information shared
    - Guardian consent required for children
    - Complete audit trail
    """,
    version=settings.APP_VERSION,
    docs_url="/api/docs" if settings.DEBUG else None,
    redoc_url="/api/redoc" if settings.DEBUG else None,
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle uncaught exceptions"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An unexpected error occurred. Please try again later.",
            "error_id": str(id(exc))  # For debugging
        }
    )


# Health check endpoint
@app.get("/api/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint for monitoring.
    """
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT
    }


# API info endpoint (moved from / to /api/info to let frontend serve /)
@app.get("/api/info", tags=["Root"])
async def api_info():
    """
    API information endpoint.
    """
    return {
        "message": f"Welcome to {settings.APP_NAME}! 🌉",
        "description": "Connecting generations through letters of love",
        "version": settings.APP_VERSION,
        "docs": "/api/docs" if settings.DEBUG else "Documentation disabled in production",
        "health": "/health"
    }


# Include routers
app.include_router(auth_router, prefix="/api")
app.include_router(users_router, prefix="/api")
app.include_router(organizations_router, prefix="/api")
app.include_router(letters_router, prefix="/api")
app.include_router(matches_router, prefix="/api")
app.include_router(campaigns_router, prefix="/api")
app.include_router(moderation_router, prefix="/api")

# Serve React frontend build (check Render build path first, then local dev path)
FRONTEND_BUILD = os.path.join(os.path.dirname(__file__), "../frontend_build")
if not os.path.isdir(FRONTEND_BUILD):
    FRONTEND_BUILD = os.path.join(os.path.dirname(__file__), "../../frontend/build")
if os.path.isdir(FRONTEND_BUILD):
    app.mount("/static", StaticFiles(directory=os.path.join(FRONTEND_BUILD, "static")), name="static")

    @app.get("/{full_path:path}", tags=["Frontend"])
    async def serve_frontend(full_path: str):
        """Serve React frontend for all non-API routes"""
        file_path = os.path.join(FRONTEND_BUILD, full_path)
        if os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(FRONTEND_BUILD, "index.html"))


# Run with: uvicorn app.main:app --reload
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
