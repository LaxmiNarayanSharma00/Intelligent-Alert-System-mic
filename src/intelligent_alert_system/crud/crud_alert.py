# File: src/intelligent_alert_system/crud/crud_alert.py
# FINAL CORRECTED VERSION

import uuid
from datetime import datetime, timezone, timedelta
from typing import Optional, List, Tuple, Dict, Any

from sqlalchemy.orm import Session
from sqlalchemy import func, desc, String, cast, Date, union_all

from src.intelligent_alert_system.models.alert import Alert, AlertStatus
from src.intelligent_alert_system.schemas.alert import AlertCreate


def create_alert(db: Session, *, alert_in: AlertCreate) -> Alert:
    """
    Create a new alert in the database and log the first history event.
    """
    
    # --- FIX FOR "Event Time N/A" ---
    # We get the data from the schema
    data = alert_in.model_dump()
    
    # Ensure timestamp exists, even if schema validation missed it
    if data.get("timestamp") is None:
        data["timestamp"] = datetime.now(timezone.utc)
    # --------------------------------

    initial_history_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "status": AlertStatus.OPEN.value,
        "details": "Alert created"
    }
    
    db_alert = Alert(
        **data,  # Use the validated data
        alert_id=f"alert_{uuid.uuid4()}",
        history=[initial_history_entry]
    )
    
    db.add(db_alert)
    db.commit()
    db.refresh(db_alert)
    return db_alert


def get_alert_by_id(db: Session, *, alert_id: int) -> Optional[Alert]:
    """
    Get a single alert by its primary key (id).
    """
    return db.query(Alert).filter(Alert.id == alert_id).first()


def update_alert_status(
    db: Session, *, alert: Alert, status: AlertStatus, reason: str
) -> Alert:
    """
    Updates the status of an existing alert and appends a
    new entry to its history log.
    """
    
    # --- FIX FOR MISSING GRAPH DATA ---
    # We must set updated_at so the trend query can find it.
    current_time = datetime.now(timezone.utc)
    # ----------------------------------

    new_history_entry = {
        "timestamp": current_time.isoformat(),
        "status": status.value,
        "details": reason
    }
    
    # Re-assign the list to trigger SQLAlchemy's change detection
    alert.history = list(alert.history) + [new_history_entry]
    
    # Set the new status and update time
    alert.status = status
    alert.updated_at = current_time # <-- THIS WAS THE MISSING LINE
    
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert


def get_recent_alert_count_for_entity(
    db: Session,
    *,
    source_type: str,
    entity_id: str,
    group_by_key: str,  # e.g., "driver_id"
    window_start: datetime
) -> int:
    """
    Counts alerts for a specific entity within a time window.
    """
    
    query = db.query(Alert).filter(
        Alert.source_type == source_type,
        Alert.timestamp >= window_start
    )

    # Check for SQLite
    if "sqlite" in db.bind.dialect.name:
        json_path = f"$.{group_by_key}"
        query = query.filter(func.json_extract(Alert.event_data, json_path) == entity_id)
    # Default to PostgreSQL
    else:
        query = query.filter(Alert.event_data[group_by_key].as_string() == entity_id)
    
    return query.count()


def get_alerts_for_auto_close(
    db: Session, *, skip: int, limit: int
) -> List[Alert]:
    """
    Gets a batch of OPEN or ESCALATED alerts.
    """
    return db.query(Alert).filter(
        Alert.status.in_([AlertStatus.OPEN, AlertStatus.ESCALATED])
    ).order_by(Alert.id).offset(skip).limit(limit).all()


def get_alert_counts_by_status(db: Session) -> List[Tuple[str, int]]:
    """
    Efficiently counts all alerts and groups them by status.
    """
    query = db.query(
        Alert.status, 
        func.count(Alert.id)
    ).group_by(Alert.status)
    
    return query.all()


def get_top_offenders(db: Session, group_by_key: str = "driver_id", limit: int = 5) -> List[Tuple[str, int]]:
    """
    Finds the top 5 entities with the most OPEN or ESCALATED alerts.
    """
    
    # Base query for active alerts
    query = db.query(Alert).filter(
        Alert.status.in_([AlertStatus.OPEN, AlertStatus.ESCALATED])
    )

    if "sqlite" in db.bind.dialect.name:
        json_path = f"$.{group_by_key}"
        json_expr = func.json_extract(Alert.event_data, json_path)
    else:
        json_expr = Alert.event_data[group_by_key].as_string()
    
    count_query = db.query(
        json_expr.label("entity_id"), 
        func.count(Alert.id).label("alert_count")
    ).filter(
        Alert.status.in_([AlertStatus.OPEN, AlertStatus.ESCALATED]),
        json_expr.isnot(None)
    ).group_by("entity_id").order_by(desc("alert_count")).limit(limit)
    
    return count_query.all()


def get_recent_auto_closed(db: Session, limit: int = 10) -> List[Alert]:
    """
    Gets the 10 most recently auto-closed alerts.
    """
    return db.query(Alert).filter(
        Alert.status == AlertStatus.AUTO_CLOSED
    ).order_by(
        desc(Alert.updated_at)
    ).limit(limit).all()


def get_alerts(
    db: Session,
    *,
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    source_type: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
) -> Tuple[List[Alert], int]:
    """
    Get a paginated list of alerts, with optional filters.
    """
    
    query = db.query(Alert)
    
    if start_date:
        query = query.filter(Alert.timestamp >= start_date)
    if end_date:
        query = query.filter(Alert.timestamp <= end_date) 
    if status:
        query = query.filter(Alert.status == status)
    if source_type:
        query = query.filter(Alert.source_type == source_type)

    total_count = query.count()

    alerts = query.order_by(
        desc(Alert.timestamp)
    ).offset(skip).limit(limit).all()
    
    return (alerts, total_count)


def get_alert_trends(db: Session, days: int = 30) -> List[Dict[str, Any]]:
    """
    Gets the count of created, escalated, and auto-closed alerts 
    per day for the last X days.
    """
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    
    if "sqlite" in db.bind.dialect.name:
        date_expr_created = func.date(Alert.created_at)
        date_expr_updated = func.date(Alert.updated_at)
    else:
        date_expr_created = func.date_trunc("day", Alert.created_at)
        date_expr_updated = func.date_trunc("day", Alert.updated_at)

    # Query 1: New alerts created
    created_q = db.query(
        date_expr_created.label("day"),
        cast("created", String).label("type"),
        func.count(Alert.id).label("count")
    ).filter(
        Alert.created_at >= cutoff
    ).group_by("day")

    # Query 2: Alerts that were escalated
    escalated_q = db.query(
        date_expr_updated.label("day"),
        cast("escalated", String).label("type"),
        func.count(Alert.id).label("count")
    ).filter(
        Alert.status == AlertStatus.ESCALATED,
        Alert.updated_at >= cutoff
    ).group_by("day")

    # Query 3: Alerts that were auto-closed
    autoclosed_q = db.query(
        date_expr_updated.label("day"),
        cast("auto_closed", String).label("type"),
        func.count(Alert.id).label("count")
    ).filter(
        Alert.status == AlertStatus.AUTO_CLOSED,
        Alert.updated_at >= cutoff
    ).group_by("day")

    # Combine all three queries
    final_query = union_all(created_q, escalated_q, autoclosed_q)
    results = db.execute(final_query).fetchall()
    
    trends = {}
    for row in results:
        # Handle potential None in day (if updated_at was null)
        if row.day is None:
            continue
            
        day_str = row.day.strftime("%Y-%m-%d")
        
        if day_str not in trends:
            trends[day_str] = {
                "date": day_str,
                "created": 0,
                "escalated": 0,
                "auto_closed": 0
            }
        
        if row.type in trends[day_str]:
            trends[day_str][row.type] = row.count

    return sorted(trends.values(), key=lambda x: x["date"])