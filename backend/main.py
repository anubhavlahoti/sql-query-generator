"""
Main application entry point
FastAPI application with proper configuration and middleware
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from config.settings import settings
from api.routes import router
from utils.logger import logger

# Validate settings on startup
try:
    settings.validate()
    logger.info("Settings validated successfully")
except ValueError as e:
    logger.error(f"Settings validation failed: {e}")
    raise

# Initialize FastAPI application
app = FastAPI(
    title="SQL Query Generator API",
    description="Generate SQL queries from natural language using Perplexity AI",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for unhandled errors"""
    logger.error(
        "Unhandled exception",
        {"error": str(exc), "path": request.url.path, "method": request.method},
    )
    return JSONResponse(
        status_code=500,
        content={
            "response_type": "error",
            "error_message": "An unexpected error occurred",
            "error_code": "INTERNAL_ERROR",
        },
    )


# Include API router
app.include_router(router, prefix="/api")


@app.on_event("startup")
async def startup_event():
    """Startup event handler"""
    logger.info(
        "Application starting",
        {
            "host": settings.HOST,
            "port": settings.PORT,
            "debug": settings.DEBUG,
            "allowed_origins": settings.ALLOWED_ORIGINS,
        },
    )


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler"""
    logger.info("Application shutting down")


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info",
    )
