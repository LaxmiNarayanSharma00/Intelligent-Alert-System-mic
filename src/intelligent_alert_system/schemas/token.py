# File: src/intelligent_alert_system/schemas/token.py

from pydantic import BaseModel
from typing import Optional

# --- (Req 1: Authentication) ---

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None