# File: src/intelligent_alert_system/api/v1/token_router.py

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated

from src.intelligent_alert_system.core import security
from src.intelligent_alert_system.schemas.token import Token

router = APIRouter()

# --- (Req 1: Authentication) ---
# This is a MOCK login. In a real system, you'd check the
# user/password against a database.
# For testing, we accept ANY username and password.

@router.post("/token", response_model=Token, tags=["Authentication"])
def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()]
):
    """
    Provides a JWT token for testing.
    
    Use 'testuser' and 'testpass' (or any other combo).
    """
    # This is a MOCK check. We are not validating the password.
    # We are just saying "if you tried to log in, here is a token."
    access_token = security.create_access_token(
        data={"sub": form_data.username}
    )
    return {"access_token": access_token, "token_type": "bearer"}