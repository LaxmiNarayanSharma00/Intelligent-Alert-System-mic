# File: src/intelligent_alert_system/api/deps.py

from typing import Generator
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from src.intelligent_alert_system.db.session import SessionLocal
from src.intelligent_alert_system.core import security
from src.intelligent_alert_system.schemas.token import TokenData

# --- (Req 1: Authentication) ---
# This defines the "Bearer" token scheme
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl=f"/api/v1/token" # We will create this endpoint next
)

def get_db() -> Generator:
    """
    Dependency to get a database session.
    Ensures the session is always closed after a request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(
    token: str = Depends(oauth2_scheme)
) -> TokenData:
    """
    Dependency to get the current user from a JWT token.
    This will be used to protect our endpoints.
    """
    payload = security.decode_access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # You could fetch the user from DB here if needed
    # For now, we just trust the username in the token
    username = payload.get("sub")
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenData(username=username)

# You can also create dependencies for permissions, e.g.:
# def get_current_active_admin_user(...):