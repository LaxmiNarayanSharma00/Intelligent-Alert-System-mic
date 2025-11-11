# File: src/intelligent_alert_system/schemas/dashboard.py

from pydantic import BaseModel, Field
from typing import List
from .alert import AlertRead # Reuse our existing schema

class SeveritySummary(BaseModel):
    """Aggregated counts of alerts by severity."""
    CRITICAL: int = 0
    ESCALATED: int = 0
    WARNING: int = 0
    INFO: int = 0
    OPEN: int = 0

class TopOffender(BaseModel):
    """Represents a single driver in the top 5 list."""
    driver_id: str
    alert_count: int

class DashboardResponse(BaseModel):
    """The main response model for the dashboard API."""
    severity_summary: SeveritySummary
    top_offenders: List[TopOffender]
    recent_auto_closed: List[AlertRead] = Field(
        ..., 
        description="List of the 10 most recently auto-closed alerts"
    )