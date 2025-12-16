"""
Goalconnect VPP Login System - Main Application Entry Point.

This module initializes the FastAPI application with:
- CSRF protection for form submissions
- Async database session management
- Jinja2 template rendering
- JWT authentication via HttpOnly cookies

Security Architecture:
- All passwords hashed with Argon2id (via pwdlib)
- CSRF tokens protect against cross-site request forgery
- JWT tokens stored in HttpOnly cookies (XSS mitigation)
- SQL injection prevented via SQLAlchemy parameterized queries
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi_csrf_protect.exceptions import CsrfProtectError

from app.core.database import engine, Base
from app.routers import auth

templates = Jinja2Templates(directory="app/templates")


# --- Application Lifecycle ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manages application startup and shutdown events.
    
    On startup:
    - Creates database tables if they don't exist
    - This ensures the reviewer can run the app immediately
    
    On shutdown:
    - Cleanup resources if needed
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Cleanup on shutdown (if needed)
    await engine.dispose()


# --- FastAPI Application ---
app = FastAPI(
    title="Goalconnect VPP Login System",
    description="Secure authentication for Virtual Power Plant management",
    version="1.0.0",
    lifespan=lifespan
)

# --- Include Routers ---
# The auth router handles /login, /register, /logout, /dashboard
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])


# --- Root Redirect ---
@app.get("/")
async def root():
    """Redirect root to login page."""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/auth/login", status_code=302)


# --- CSRF Exception Handler ---
@app.exception_handler(CsrfProtectError)
async def csrf_exception_handler(request: Request, exc: CsrfProtectError):
    """
    Handles CSRF validation errors globally.
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": "セキュリティトークンが無効です。ページを更新してください。"}
    )
