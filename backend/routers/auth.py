"""Authentication router: login, logout, token refresh."""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timedelta, timezone

from backend.services.database import DatabaseService, get_database
from backend.services.auth import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_token,
)


router = APIRouter(prefix="/api/auth", tags=["auth"])
security = HTTPBearer()


# ========================================
# MODELS
# ========================================

class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: dict


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ========================================
# DEPENDENCIES
# ========================================

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: DatabaseService = Depends(get_database)
) -> dict:
    """Dependency to get current authenticated user."""
    token = credentials.credentials
    
    # Decode token
    payload = decode_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check token type
    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Get user from database
    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = await db.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if user is blocked
    if user.get("is_blocked", False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is blocked",
        )
    
    return user


async def require_admin(user: dict = Depends(get_current_user)) -> dict:
    """Dependency to require admin role."""
    if user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return user


# ========================================
# ENDPOINTS
# ========================================

@router.post("/login", response_model=LoginResponse)
async def login(
    login_data: LoginRequest,
    request: Request,
    db: DatabaseService = Depends(get_database)
):
    """
    Login with username/password.
    
    For now, hardcoded: admin/admin
    """
    # Hardcoded admin user
    if login_data.username == "admin" and login_data.password == "admin":
        # Check if admin user exists in DB
        user = await db.get_user_by_username("admin")
        
        if not user:
            # Create admin user on first login
            now = datetime.now(timezone.utc)
            
            user_id = await db.create_user({
                "username": "admin",
                "password_hash": get_password_hash("admin"),  # In production, never store plain passwords!
                "google_id": "hardcoded-admin",  # Required by schema
                "email": "admin@example.com",  # Must match email pattern
                "name": "Administrator",
                "role": "admin",
                "subscription_plan": "enterprise",  # Admin has full access
                "subscription_status": "active",
                "daily_requests_count": 0,
                "daily_requests_reset_at": now,
                "total_requests": 0,  # Will be converted to long by MongoDB
                "is_blocked": False,
                "created_at": now,
                "last_login": now,
            })
            user = await db.get_user_by_id(user_id)
        else:
            # Update last login
            await db.update_user_last_login(str(user["_id"]))
        
        # Create tokens
        token_data = {
            "user_id": str(user["_id"]),
            "username": user["username"],
            "role": user["role"],
            "subscription_plan": user["subscription_plan"]
        }
        
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token({"user_id": str(user["_id"])})
        
        # Save refresh token to DB
        token_hash_value = hash_token(refresh_token)
        expires_at = datetime.utcnow()
        expires_at += timedelta(days=30)
        
        await db.save_refresh_token(
            user_id=str(user["_id"]),
            token_hash=token_hash_value,
            expires_at=expires_at,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent")
        )
        
        # Return response
        return LoginResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            user={
                "id": str(user["_id"]),
                "username": user["username"],
                "role": user["role"],
                "subscription_plan": user["subscription_plan"],
            }
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    refresh_data: RefreshRequest,
    db: DatabaseService = Depends(get_database)
):
    """Refresh access token using refresh token."""
    # Decode refresh token
    payload = decode_token(refresh_data.refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
        )
    
    # Check if token exists in DB
    token_hash_value = hash_token(refresh_data.refresh_token)
    token_doc = await db.get_refresh_token(token_hash_value)
    if not token_doc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token not found or revoked",
        )
    
    # Get user
    user_id = payload.get("user_id")
    user = await db.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )
    
    # Update token last_used_at
    await db.update_refresh_token_used(token_hash_value)
    
    # Create new access token
    token_data = {
        "user_id": str(user["_id"]),
        "username": user["username"],
        "role": user["role"],
        "subscription_plan": user["subscription_plan"]
    }
    access_token = create_access_token(token_data)
    
    return TokenResponse(access_token=access_token)


@router.post("/logout")
async def logout(
    refresh_data: RefreshRequest,
    db: DatabaseService = Depends(get_database)
):
    """Logout by invalidating refresh token."""
    token_hash_value = hash_token(refresh_data.refresh_token)
    await db.delete_refresh_token(token_hash_value)
    
    return {"message": "Logged out successfully"}


@router.get("/me")
async def get_current_user_info(user: dict = Depends(get_current_user)):
    """Get current user information."""
    return {
        "id": str(user["_id"]),
        "username": user["username"],
        "email": user.get("email"),
        "name": user.get("name"),
        "role": user["role"],
        "subscription_plan": user["subscription_plan"],
        "subscription_status": user.get("subscription_status"),
        "daily_requests_count": user.get("daily_requests_count", 0),
        "total_requests": user.get("total_requests", 0),
        "created_at": user["created_at"].isoformat() if user.get("created_at") else None,
        "last_login": user["last_login"].isoformat() if user.get("last_login") else None,
    }
