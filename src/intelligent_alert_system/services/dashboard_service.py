# File: src/intelligent_alert_system/services/dashboard_service.py

from sqlalchemy.orm import Session
from fastapi_cache.decorator import cache  # <-- ADD THIS IMPORT
from src.intelligent_alert_system.crud import crud_alert
from src.intelligent_alert_system.schemas.dashboard import (
    DashboardResponse, 
    SeveritySummary, 
    TopOffender
)
from src.intelligent_alert_system.models.alert import AlertStatus
from src.intelligent_alert_system.db.session import SessionLocal  # <-- IMPORT THIS

# --- (Req 5: Trade-off) ---
# We are making this a standalone function and caching it.
# To make the cache key stable, this function CANNOT take any
# arguments (like a 'db' session) that change on every request.
#
# Trade-off: This function must create its own DB session,
# which is a small break from the dependency injection pattern,
# but is the standard way to cache database-driven functions.

@cache(expire=60)
def get_dashboard_data() -> DashboardResponse:
    """
    Calls all necessary CRUD functions and assembles the
    final dashboard response model.
    
    This function is cached for 60 seconds.
    It creates its own DB session internally.
    """
    
    # Create its own session
    db = SessionLocal()
    
    try:
        # 1. Get Severity Summary
        status_counts = crud_alert.get_alert_counts_by_status(db)
        summary = SeveritySummary()
        status_map = {item[0].value: item[1] for item in status_counts}
        summary.OPEN = status_map.get(AlertStatus.OPEN, 0)
        summary.ESCALATED = status_map.get(AlertStatus.ESCALATED, 0)

        # 2. Get Top Offenders
        offender_tuples = crud_alert.get_top_offenders(db, limit=5)
        top_offenders = [
            TopOffender(driver_id=driver, alert_count=count)
            for driver, count in offender_tuples
        ]

        # 3. Get Recent Auto-Closed
        recent_auto_closed = crud_alert.get_recent_auto_closed(db, limit=10)
    
    finally:
        db.close() # Always close the session

    # 4. Assemble and return
    return DashboardResponse(
        severity_summary=summary,
        top_offenders=top_offenders,
        recent_auto_closed=recent_auto_closed
    )

# --- We no longer need the class ---
# class DashboardService:
#    ...