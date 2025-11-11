# File: src/intelligent_alert_system/db/session.py

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.intelligent_alert_system.core.config import settings

# create_engine is the entry point to the database.
# connect_args is only needed for SQLite. Remove for PostgreSQL.
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {},
    echo=True
)

# SessionLocal is a factory for new Session objects.
# The session is the "handle" to the database for ORM operations.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)