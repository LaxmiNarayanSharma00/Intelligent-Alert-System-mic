# File: src/intelligent_alert_system/schemas/user.py

from pydantic import BaseModel

# This is just for the login form,
# we are not creating a user model yet.
class User(BaseModel):
    username: str
    email: str | None = None
    full_name: str | None = None
    disabled: bool | None = None