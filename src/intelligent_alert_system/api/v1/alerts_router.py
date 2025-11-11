# File: src/intelligent_alert_system/api/v1/alerts_router.py

from fastapi import APIRouter, Depends, HTTPException, status,Query
from sqlalchemy.orm import Session
from typing import Optional,List, Any # <-- Add List, Any
from src.intelligent_alert_system.api import deps
from src.intelligent_alert_system.schemas.alert import AlertCreate, AlertRead
from src.intelligent_alert_system.services.alert_service import AlertService
from src.intelligent_alert_system.schemas.token import TokenData # For auth
from datetime import datetime
from src.intelligent_alert_system.crud import crud_alert
from src.intelligent_alert_system.models.alert import AlertStatus, Alert
from pydantic import BaseModel

router = APIRouter()
# --- Schema for paginated response ---
class AlertsResponse(BaseModel):
    total: int
    alerts: List[AlertRead]
@router.get(
    "/alerts",
    response_model=AlertsResponse,
    tags=["Alerts"]
)

def read_alerts(
    *,
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 50,
    status: Optional[str] = Query(None),
    source_type: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),    
    current_user: TokenData = Depends(deps.get_current_user)
):
    """
    Retrieve a paginated and filterable list of all alerts.
    """
    alerts, total_count = crud_alert.get_alerts(
        db,
        skip=skip,
        limit=limit,
        status=status,
        source_type=source_type,
        start_date=start_date, # <-- Pass them
        end_date=end_date
    )
    return {"total": total_count, "alerts": alerts}


@router.patch(
    "/alerts/{alert_id}/resolve",
    response_model=AlertRead,
    tags=["Alerts"]
)
def resolve_alert(
    *,
    db: Session = Depends(deps.get_db),
    alert_id: int, # Using the internal integer ID
    current_user: TokenData = Depends(deps.get_current_user)
):
    """
    Manually resolve an alert.
    (Req 4: Manual Resolution)
    """
    alert = crud_alert.get_alert_by_id(db, alert_id=alert_id)
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )
    
    if alert.status in [AlertStatus.RESOLVED, AlertStatus.AUTO_CLOSED]:
        # (Req 3: Idempotency)
        return alert # Already closed, just return it
    
    alert = crud_alert.update_alert_status(
        db=db,
        alert=alert,
        status=AlertStatus.RESOLVED,
        reason=f"Manually resolved by user {current_user.username}"
    )
    return alert

@router.post(
    "/alerts",
    response_model=AlertRead,
    status_code=status.HTTP_201_CREATED,
    tags=["Alerts"]
)
def create_new_alert(
    *,
    alert_in: AlertCreate,
    db: Session = Depends(deps.get_db),
    # --- (Req 1: Authentication) ---
    # This dependency protects the endpoint.
    # Only requests with a valid Bearer token will be allowed.
    current_user: TokenData = Depends(deps.get_current_user) 
):
    """
    Ingest a new alert into the system.
    
    Requires authentication.
    """
    # (Req 4: OOPS)
    # The router's job is to:
    # 1. Handle HTTP details (request, response, auth)
    # 2. Call the service layer with the validated data
    
    service = AlertService(db)
    
    # (Req 8: Error Handling)
    # The service will handle business logic errors and raise
    # HTTPExceptions, which FastAPI will automatically handle.
    try:
        db_alert = service.ingest_alert(alert_in=alert_in)
        return db_alert
    except HTTPException as e:
        # Re-raise known HTTP exceptions from the service
        raise e
    except Exception as e:
        # Catch any unexpected errors
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred on the server: {str(e)}"
        )