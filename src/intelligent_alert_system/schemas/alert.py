# File: src/intelligent_alert_system/schemas/alert.py

import uuid
from pydantic import BaseModel, Field, field_validator
from datetime import datetime, timezone
from typing import Dict, Any, Optional,List

# --- (Req 4: OOPS & Req 1: Centralized Alert Management) ---

# Import the enum from the model to ensure consistency
from src.intelligent_alert_system.models.alert import AlertStatus

# Base schema with shared attributes
class AlertBase(BaseModel):
    source_type: str = Field(..., description="Source module, e.g., 'overspeed', 'compliance'")
    severity: str = Field(default="INFO", description="Severity level: INFO, WARNING, CRITICAL")
    event_data: Dict[str, Any] = Field(..., description="Dynamic data, e.g., {'driver_id': 'D123'}")
    timestamp: Optional[datetime] = None

    @field_validator('source_type')
    def source_type_not_empty(cls, v):
        if not v.strip():
            raise ValueError('source_type cannot be empty')
        return v

# Schema for creating a new alert (API input)
# === UPDATE THIS CLASS ===
class AlertCreate(AlertBase):
    status: AlertStatus = AlertStatus.OPEN
    
    # --- ADD THIS VALIDATOR BACK ---
    # This ensures that if the source doesn't provide a timestamp,
    # we set it to 'now'. This fixes the NULL bug.
    @field_validator("timestamp", mode="before")
    @classmethod
    def set_timestamp_now_if_none(cls, v):
        if v is None:
            return datetime.now(timezone.utc)
        return v

# Schema for tracking alert history (for the drill-down)
class AlertHistory(BaseModel):
    timestamp: datetime
    status: str
    details: str

# Schema for reading an alert from the DB (API output)
class AlertRead(AlertBase):
    id: int
    alert_id: str
    status: AlertStatus
    timestamp: datetime
    created_at: datetime
    updated_at: Optional[datetime] = None

    history: List[AlertHistory] = []
    class Config:
        # This allows Pydantic to read data from ORM models
        from_attributes = True
