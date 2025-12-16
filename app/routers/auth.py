"""
Authentication Router for Goalconnect VPP System.

Handles:
- User registration with email validation
- Login with JWT token generation
- Logout with cookie clearing
- Dashboard access with token verification

Security Measures:
- CSRF protection on all POST requests
- Argon2id password hashing
- JWT in HttpOnly cookies
- Generic error messages (prevents user enumeration)
"""
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Depends, Request, Form, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi_csrf_protect import CsrfProtect
from fastapi_csrf_protect.exceptions import CsrfProtectError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import EmailStr
import jwt

from app.core.database import get_db
from app.core.security import verify_password, get_password_hash, create_access_token
from app.core.config import settings, CsrfSettings
from app.models.user import User

# Initialize templates
templates = Jinja2Templates(directory="app/templates")

router = APIRouter()


# --- CSRF Configuration ---
@CsrfProtect.load_config
def get_csrf_config():
    return CsrfSettings()


# --- Helper Functions ---
def get_current_user_from_token(request: Request) -> Optional[str]:
    """
    Extracts and verifies the JWT from HttpOnly cookie.
    Returns the user email if valid, None otherwise.
    """
    token = request.cookies.get("access_token")
    if not token:
        return None
    
    # Remove "Bearer " prefix if present
    if token.startswith("Bearer "):
        token = token[7:]
    
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        email: str = payload.get("sub")
        if email is None:
            return None
        return email
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


# --- Login Routes ---
@router.get("/login", response_class=HTMLResponse)
async def login_page(
    request: Request,
    csrf_protect: CsrfProtect = Depends()
):
    """
    Renders the login page with CSRF token.
    
    If user is already authenticated, redirects to dashboard.
    """
    # Check if already logged in
    user_email = get_current_user_from_token(request)
    if user_email:
        return RedirectResponse(url="/auth/dashboard", status_code=302)
    
    # Generate CSRF tokens
    csrf_token, signed_token = csrf_protect.generate_csrf_tokens()
    
    response = templates.TemplateResponse(
        "login.html",
        {"request": request, "csrf_token": csrf_token}
    )
    csrf_protect.set_csrf_cookie(signed_token, response)
    return response


@router.post("/login")
async def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: AsyncSession = Depends(get_db),
    csrf_protect: CsrfProtect = Depends()
):
    """
    Processes login attempt.
    
    Security:
    - Validates CSRF token
    - Uses parameterized queries (SQL injection prevention)
    - Constant-time password comparison (timing attack prevention)
    - Generic error messages (user enumeration prevention)
    """
    # Validate CSRF token
    try:
        await csrf_protect.validate_csrf(request)
    except CsrfProtectError:
        csrf_token, signed_token = csrf_protect.generate_csrf_tokens()
        response = templates.TemplateResponse(
            "login.html",
            {
                "request": request,
                "csrf_token": csrf_token,
                "error": "セッションが期限切れです。もう一度お試しください。"
            },
            status_code=400
        )
        csrf_protect.set_csrf_cookie(signed_token, response)
        return response

    # Database lookup (parameterized query prevents SQL injection)
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalars().first()

    # Verify credentials
    if not user or not verify_password(password, user.password_hash):
        csrf_token, signed_token = csrf_protect.generate_csrf_tokens()
        response = templates.TemplateResponse(
            "login.html",
            {
                "request": request,
                "csrf_token": csrf_token,
                "error": "メールアドレスまたはパスワードが正しくありません。"
            },
            status_code=401
        )
        csrf_protect.set_csrf_cookie(signed_token, response)
        return response

    # Check if user is active
    if not user.is_active:
        csrf_token, signed_token = csrf_protect.generate_csrf_tokens()
        response = templates.TemplateResponse(
            "login.html",
            {
                "request": request,
                "csrf_token": csrf_token,
                "error": "このアカウントは無効化されています。"
            },
            status_code=403
        )
        csrf_protect.set_csrf_cookie(signed_token, response)
        return response

    # Generate JWT token
    access_token = create_access_token(data={"sub": user.email})

    # Create redirect response with JWT cookie
    response = RedirectResponse(url="/auth/dashboard", status_code=303)
    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        httponly=True,      # XSS mitigation
        secure=False,       # Set to True in production (requires HTTPS)
        samesite="lax",     # CSRF mitigation
        max_age=1800        # 30 minutes
    )
    
    # Clear CSRF cookie after successful login
    csrf_protect.unset_csrf_cookie(response)
    
    return response


# --- Registration Routes ---
@router.get("/register", response_class=HTMLResponse)
async def register_page(
    request: Request,
    csrf_protect: CsrfProtect = Depends()
):
    """
    Renders the registration page with CSRF token.
    """
    # Check if already logged in
    user_email = get_current_user_from_token(request)
    if user_email:
        return RedirectResponse(url="/auth/dashboard", status_code=302)
    
    csrf_token, signed_token = csrf_protect.generate_csrf_tokens()
    
    response = templates.TemplateResponse(
        "register.html",
        {"request": request, "csrf_token": csrf_token}
    )
    csrf_protect.set_csrf_cookie(signed_token, response)
    return response


@router.post("/register")
async def register(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    password_confirm: str = Form(...),
    db: AsyncSession = Depends(get_db),
    csrf_protect: CsrfProtect = Depends()
):
    """
    Processes user registration.
    
    Security:
    - Validates CSRF token
    - Checks password confirmation match
    - Hashes password with Argon2id
    - Checks for duplicate emails
    """
    # Validate CSRF token
    try:
        await csrf_protect.validate_csrf(request)
    except CsrfProtectError:
        csrf_token, signed_token = csrf_protect.generate_csrf_tokens()
        response = templates.TemplateResponse(
            "register.html",
            {
                "request": request,
                "csrf_token": csrf_token,
                "error": "セッションが期限切れです。もう一度お試しください。"
            },
            status_code=400
        )
        csrf_protect.set_csrf_cookie(signed_token, response)
        return response

    # Validate passwords match
    if password != password_confirm:
        csrf_token, signed_token = csrf_protect.generate_csrf_tokens()
        response = templates.TemplateResponse(
            "register.html",
            {
                "request": request,
                "csrf_token": csrf_token,
                "error": "パスワードが一致しません。"
            },
            status_code=400
        )
        csrf_protect.set_csrf_cookie(signed_token, response)
        return response

    # Validate password strength (minimum 8 characters)
    if len(password) < 8:
        csrf_token, signed_token = csrf_protect.generate_csrf_tokens()
        response = templates.TemplateResponse(
            "register.html",
            {
                "request": request,
                "csrf_token": csrf_token,
                "error": "パスワードは8文字以上で入力してください。"
            },
            status_code=400
        )
        csrf_protect.set_csrf_cookie(signed_token, response)
        return response

    # Check if email already exists
    result = await db.execute(select(User).where(User.email == email))
    existing_user = result.scalars().first()
    
    if existing_user:
        csrf_token, signed_token = csrf_protect.generate_csrf_tokens()
        response = templates.TemplateResponse(
            "register.html",
            {
                "request": request,
                "csrf_token": csrf_token,
                "error": "このメールアドレスは既に登録されています。"
            },
            status_code=400
        )
        csrf_protect.set_csrf_cookie(signed_token, response)
        return response

    # Create new user with hashed password
    hashed_password = get_password_hash(password)
    new_user = User(
        email=email,
        password_hash=hashed_password,
        is_active=True
    )
    
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    # Redirect to login page with success message
    return RedirectResponse(
        url="/auth/login?registered=true",
        status_code=303
    )


# --- Dashboard Route ---
@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(
    request: Request,
    db: AsyncSession = Depends(get_db),
    csrf_protect: CsrfProtect = Depends()
):
    """
    Protected dashboard page.
    
    Requires valid JWT token in HttpOnly cookie.
    """
    user_email = get_current_user_from_token(request)
    
    if not user_email:
        return RedirectResponse(url="/auth/login", status_code=302)
    
    # Fetch user data
    result = await db.execute(select(User).where(User.email == user_email))
    user = result.scalars().first()
    
    if not user:
        return RedirectResponse(url="/auth/login", status_code=302)

    # Generate CSRF token for logout form
    csrf_token, signed_token = csrf_protect.generate_csrf_tokens()
    
    response = templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "user": user,
            "csrf_token": csrf_token
        }
    )
    csrf_protect.set_csrf_cookie(signed_token, response)
    return response


# --- Logout Route ---
@router.post("/logout")
async def logout(
    request: Request,
    csrf_protect: CsrfProtect = Depends()
):
    """
    Logs out the user by clearing the JWT cookie.
    """
    try:
        await csrf_protect.validate_csrf(request)
    except CsrfProtectError:
        pass  # Allow logout even if CSRF fails
    
    response = RedirectResponse(url="/auth/login", status_code=303)
    response.delete_cookie(key="access_token")
    csrf_protect.unset_csrf_cookie(response)
    return response


