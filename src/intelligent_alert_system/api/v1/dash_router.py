# File: src/intelligent_alert_system/api/v1/dash_router.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from src.intelligent_alert_system.api import deps
from src.intelligent_alert_system.schemas.dashboard import DashboardResponse
from src.intelligent_alert_system.services import dashboard_service
from src.intelligent_alert_system.schemas.token import TokenData # For auth
from src.intelligent_alert_system.services.rule_engine import RuleEngine # <-- New
from src.intelligent_alert_system.crud import crud_alert # <-- New
from typing import List, Any, Dict # <-- New
from fastapi_cache.decorator import cache # <-- New


router = APIRouter()

@router.get(
    "/dashboard/summary",
    response_model=DashboardResponse,
    tags=["Dashboard"]
)

async def get_dashboard_summary(
    *,

    # --- (Req 1: Authentication) ---
    current_user: TokenData = Depends(deps.get_current_user)
):
    """
    Get a summary of all dashboard metrics.
    
    This endpoint is cached for 60 seconds.
    """
    try:
        
        return await dashboard_service.get_dashboard_data()
    except Exception as e:
        # (Req 8: Error Handling)
        print(f"Error generating dashboard: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while generating the dashboard: {str(e)}"
        )
    

@router.get(
    "/dashboard/trends",
    response_model=List[Dict[str, Any]],
    tags=["Dashboard"]
)

@cache(expire=600) # Cache this for 10 minutes, it's expensive
async def get_dashboard_trends(
    *,
    db: Session = Depends(deps.get_db),
    current_user: TokenData = Depends(deps.get_current_user)
):
    """
    Get alert trend data for the last 30 days.
    (Req 3: Trend Over Time)
    """
    try:
        return crud_alert.get_alert_trends(db, days=30)
    except Exception as e:
        print(f"Error generating trends: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while generating trends: {str(e)}"
        )

@router.get(
    "/dashboard/rules",
    response_model=Dict[str, Any],
    tags=["Dashboard"]
)

@cache(expire=3600) # Cache rules for 1 hour
async def get_rule_configuration(
    *,
    current_user: TokenData = Depends(deps.get_current_user)
):
    """
    Get the currently loaded rule configuration.
    (Req 5: Configuration Overview)
    """
    try:
        # The RuleEngine loads the config on init
        rule_engine = RuleEngine()
        return rule_engine.config.rules
    except Exception as e:
        print(f"Error loading rules: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not load rule configuration."
        )    