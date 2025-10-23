"""Main FastAPI application"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.database import init_db, close_db
from app.api import amazon, performance, sync, links

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle events for FastAPI application"""
    # Startup
    logger.info("Starting Merge Amazon Associates Integration")
    init_db()
    logger.info("Database initialized")
    
    yield
    
    # Shutdown
    logger.info("Shutting down...")
    close_db()
    logger.info("Database connections closed")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    ## Amazon Associates Integration for Instagram Influencers
    
    This API provides comprehensive Amazon Associates performance tracking and analytics
    for Instagram influencers using the Merge platform.
    
    ### Features
    
    * 🔐 **Secure Authentication** - Connect Amazon Associates account with encrypted credential storage
    * 📊 **Performance Tracking** - Track clicks, orders, revenue, and commission at link and post level
    * 🎯 **Post Analytics** - See which Instagram posts generate the most revenue
    * 🔄 **Automatic Sync** - Daily automated data synchronization
    * 🔗 **Link Matching** - Automatically match affiliate links to Instagram posts
    * 🌍 **Multi-Market** - Support for US, DE, UK, FR, ES, IT, CA, JP markets
    
    ### Getting Started
    
    1. **Connect Amazon Account**: POST /api/v1/amazon/connect
    2. **Upload Performance Data**: POST /api/v1/sync/upload-csv/{user_id}
    3. **View Performance**: GET /api/v1/performance/posts?user_id={user_id}
    
    ### Authentication
    
    All endpoints require user authentication. Include user_id in requests.
    
    ### Rate Limits
    
    - 60 requests per minute per user
    - Sync operations: 10 per hour
    
    ### Support
    
    For issues or questions, contact support or check the documentation.
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint
    
    Returns API status and version information.
    """
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT
    }


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/health"
    }


# Include routers
app.include_router(amazon.router)
app.include_router(performance.router)
app.include_router(sync.router)
app.include_router(links.router)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Handle unexpected exceptions"""
    logger.error(f"Unexpected error: {exc}", exc_info=True)
    
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc) if settings.DEBUG else "An unexpected error occurred"
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )

