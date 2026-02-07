"""Main FastAPI application"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from fastapi.requests import Request
from fastapi.middleware.cors import CORSMiddleware

from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

from contextlib import asynccontextmanager
import logging

from .infrastructure.database.session import engine
from .infrastructure.database.base import CustomBase
from .presentation.api import api_router
from .infrastructure.config.settings import get_settings


# Configure structured JSON logging
import json
import logging
from pythonjsonlogger import jsonlogger

class StructuredLogger:
    def __init__(self, name):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        
        # Create JSON formatter
        formatter = jsonlogger.JsonFormatter(
            '%(asctime)s %(name)s %(levelname)s %(message)s %(service)s %(environment)s',
            rename_fields={'asctime': 'timestamp', 'levelname': 'level', 'name': 'logger'}
        )
        
        # Add handler
        handler = logging.StreamHandler()
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
    
    def info(self, message, **kwargs):
        extra = {
            'service': 'restaurant-api',
            'environment': 'development',
            **kwargs
        }
        self.logger.info(message, extra=extra)
    
    def error(self, message, **kwargs):
        extra = {
            'service': 'restaurant-api',
            'environment': 'development',
            **kwargs
        }
        self.logger.error(message, extra=extra)
    
    def warning(self, message, **kwargs):
        extra = {
            'service': 'restaurant-api',
            'environment': 'development',
            **kwargs
        }
        self.logger.warning(message, extra=extra)

# Initialize structured logger
logger = StructuredLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Starting restaurant booking system...")
    
    # Create database tables
    CustomBase.metadata.create_all(bind=engine)
    logger.info("Database tables created")
    
    yield
    
    # Shutdown
    logger.info("Shutting down restaurant booking system...")


# Create FastAPI application

def create_application() -> FastAPI:
    app =  FastAPI(
        title="Restaurant Booking System",
        description="A modern restaurant table booking system with FastAPI",
        version="1.0.0"
    )
    app.include_router(api_router, prefix="/api/v1")

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/")
    async def root():
        """Root endpoint"""
        return {
            "message": "Restaurant Booking System API",
            "version": "1.0.0",
            "docs": "/docs"
        }


    @app.get("/health")
    async def health_check():
        """Health check endpoint"""
        return {
            "status": "healthy",
            "database": "connected",
            "version": "1.0.0"
        }
    
    @app.exception_handler(Exception)
    async def global_exception_handler(request, exc):
        """Global exception handler"""
        logger.error(f"Global exception: {exc}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )

    return app
app = create_application()

REQUESTS = Counter('api_requests_total', 'Total API requests', ['endpoint'])

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    response = await call_next(request)
    REQUESTS.labels(endpoint=request.url.path).inc()
    return response


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
