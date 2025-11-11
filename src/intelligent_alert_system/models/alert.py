# File: src/intelligent_alert_system/models/alert.py

import enum
from sqlalchemy import Column, Integer, String, DateTime, Enum, JSON
from sqlalchemy.sql import func
from src.intelligent_alert_system.db.base import Base

# --- (Req 4: OOPS & Req 1: Centralized Alert Management) ---

class AlertStatus(str, enum.Enum):
    OPEN = "OPEN"
    ESCALATED = "ESCALATED"
    AUTO_CLOSED = "AUTO_CLOSED"
    RESOLVED = "RESOLVED"

class Alert(Base):
    __tablename__ = "alerts"

    # Core Fields
    id = Column(Integer, primary_key=True, index=True)
    alert_id = Column(String, unique=True, index=True, nullable=False) # Public-facing ID
    source_type = Column(String, index=True, nullable=False) # e.g., "overspeed", "compliance"
    severity = Column(String, nullable=False, default="INFO") # "INFO", "WARNING", "CRITICAL"
    status = Column(Enum(AlertStatus), default=AlertStatus.OPEN, index=True)
    
    # Timestamps
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Metadata
    event_data = Column(JSON) # Store driver_id, vehicle_id, document_type, etc.
    history = Column(JSON, default=list)
    
    def __repr__(self):
        return f"<Alert(id={self.id}, type='{self.source_type}', status='{self.status}')>"