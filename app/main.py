"""
Organization Management Service - Main Application
FastAPI application entry point with router registration and lifecycle events.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import DatabaseManager
from app.routes import organization_router, admin_router
from app.config import get_settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    Handles startup and shutdown events.
    """
    # Startup
    print("🚀 Starting Organization Management Service...")
    await DatabaseManager.connect()
    
    yield
    
    # Shutdown
    print("👋 Shutting down...")
    await DatabaseManager.disconnect()


# Create FastAPI application
app = FastAPI(
    title="Organization Management Service",
    description="""
## Multi-Tenant Organization Management API

A backend service that supports creating and managing organizations 
in a multi-tenant style architecture using MongoDB.

### Features:
- **Organization Management**: Create, read, update, and delete organizations
- **Dynamic Collections**: Automatic MongoDB collection creation per organization
- **JWT Authentication**: Secure admin authentication with JWT tokens
- **Master Database**: Centralized metadata storage for all organizations

### Authentication:
Protected endpoints require a JWT token obtained from the `/admin/login` endpoint.
Include the token in the `Authorization` header as `Bearer <token>`.
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(organization_router)
app.include_router(admin_router)


@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint."""
    return {
        "service": "Organization Management Service",
        "status": "healthy",
        "version": "1.0.0"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Detailed health check endpoint."""
    settings = get_settings()
    
    return {
        "status": "healthy",
        "database": settings.database_name,
        "version": "1.0.0"
    }
