# File: src/intelligent_alert_system/db/base.py

from sqlalchemy.orm import DeclarativeBase

# --- (Req 4: OOPS) ---
# This is the base class all our SQLAlchemy models will inherit from.
class Base(DeclarativeBase):
    pass