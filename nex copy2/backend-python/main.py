"""
TMS Backend API - Transportation Management System
FastAPI application entry point with route configuration and middleware setup
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pathlib import Path
import time
import uuid

from config import settings, logger
from database import Base, engine
from routes import auth, public, admin
from models import User, Bus, Driver, Route, Schedule, Booking

# Create database tables
try:
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created/verified")
except Exception as e:
    logger.error(f"Failed to create database tables: {str(e)}")
    raise

# Initialize FastAPI application
app = FastAPI(
    title="TMS Backend API",
    description="Transportation Management System Backend - Bus Scheduling & Booking",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# Add security middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "*"] if settings.debug else ["localhost"]
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Custom middleware for request tracking and logging
@app.middleware("http")
async def add_request_context(request: Request, call_next):
    """
    Add request tracking and logging middleware.
    Tracks request ID, execution time, and logs all requests.
    """
    # Generate unique request ID
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    
    # Track request start time
    start_time = time.time()
    
    # Log incoming request
    logger.info(f"[{request_id}] {request.method} {request.url.path} from {request.client.host if request.client else 'unknown'}")
    
    try:
        # Process request
        response = await call_next(request)
        
        # Calculate execution time
        execution_time = time.time() - start_time
        
        # Add request ID to response headers
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = str(execution_time)
        
        # Log response
        logger.info(f"[{request_id}] Response {response.status_code} ({execution_time:.3f}s)")
        
        return response
        
    except Exception as e:
        execution_time = time.time() - start_time
        logger.error(f"[{request_id}] Error: {str(e)} ({execution_time:.3f}s)")
        
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error", "request_id": request_id}
        )


# Exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions with request tracking"""
    request_id = getattr(request.state, "request_id", "unknown")
    logger.warning(f"[{request_id}] HTTP {exc.status_code}: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "request_id": request_id},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions with request tracking"""
    request_id = getattr(request.state, "request_id", "unknown")
    logger.error(f"[{request_id}] Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "request_id": request_id},
    )


# API Routes
api_prefix = settings.api_prefix

# Include routers with versioned API prefix
app.include_router(auth.router, prefix=f"{api_prefix}/auth", tags=["Authentication"])
app.include_router(public.router, prefix=api_prefix, tags=["Public"])
app.include_router(admin.router, prefix=f"{api_prefix}/admin", tags=["Admin"])

# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint for monitoring.
    Returns application and database status.
    """
    return {
        "ok": True,
        "service": "TMS Backend API",
        "version": "1.0.0",
        "environment": settings.environment
    }


# Serve static files and frontend
frontend_path = Path(__file__).parent.parent / "frontend"

if frontend_path.exists():
    # Mount assets
    assets_path = frontend_path / "assets"
    if assets_path.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_path)), name="assets")
        logger.info(f"Static files mounted from {assets_path}")
else:
    logger.warning(f"Frontend directory not found at {frontend_path}")


# Serve HTML pages
@app.get("/", tags=["Frontend"])
async def serve_index():
    """Serve main index page"""
    index_file = frontend_path / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    logger.warning("index.html not found")
    return {"error": "Frontend not found"}


@app.get("/login", tags=["Frontend"])
async def serve_login():
    """Serve login page"""
    login_file = frontend_path / "login.html"
    if login_file.exists():
        return FileResponse(login_file)
    logger.warning("login.html not found")
    return {"error": "Login page not found"}


@app.get("/login.html", tags=["Frontend"])
async def serve_login_html():
    """Serve login page via .html path"""
    login_file = frontend_path / "login.html"
    if login_file.exists():
        return FileResponse(login_file)
    logger.warning("login.html not found")
    return {"error": "Login page not found"}


@app.get("/admin", tags=["Frontend"])
async def serve_admin():
    """Serve admin dashboard"""
    admin_file = frontend_path / "admin.html"
    if admin_file.exists():
        return FileResponse(admin_file)
    logger.warning("admin.html not found")
    return {"error": "Admin page not found"}


@app.get("/admin.html", tags=["Frontend"])
async def serve_admin_html():
    """Serve admin page via .html path"""
    admin_file = frontend_path / "admin.html"
    if admin_file.exists():
        return FileResponse(admin_file)
    logger.warning("admin.html not found")
    return {"error": "Admin page not found"}


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    logger.info("=" * 50)
    logger.info("TMS Backend API Starting Up")
    logger.info("=" * 50)
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Database: {settings.database_url}")
    logger.info(f"API Prefix: {settings.api_prefix}")
    logger.info(f"Debug Mode: {settings.debug}")
    logger.info("=" * 50)


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("TMS Backend API Shutting Down")
    engine.dispose()
    logger.info("Database connections closed")


if __name__ == "__main__":
    import uvicorn
    logger.info(f"Starting Uvicorn server on {settings.host}:{settings.port}")
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
