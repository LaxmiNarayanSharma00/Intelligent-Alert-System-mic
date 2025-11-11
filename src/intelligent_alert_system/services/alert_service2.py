# File: src/intelligent_alert_system/services/alert_service.py

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status

from src.intelligent_alert_system.crud import crud_alert
from src.intelligent_alert_system.schemas.alert import AlertCreate, AlertRead
from src.intelligent_alert_system.models.alert import Alert

# --- (Req 4: OOPS) ---
# This service encapsulates the business logic for alerts.
# It uses the CRUD layer for DB access.

class AlertService:
    
    def __init__(self, db: Session):
        self.db = db
        # In Phase 2, we will inject the RuleEngine here:
        # self.rule_engine = RuleEngine() 

    def ingest_alert(self, *, alert_in: AlertCreate) -> Alert:
        """
        Main logic for ingesting a new alert.
        1. Validates input (done by Pydantic)
        2. Saves to database
        3. (Future) Triggers rule engine
        """
        
        # --- (Req 8: Error Handling) ---
        # Handle potential database errors, like a unique constraint violation
        # (though we are using UUIDs, this is a good pattern).
        try:
            db_alert = crud_alert.create_alert(self.db, alert_in=alert_in)
        except IntegrityError as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Alert creation failed. Integrity error: {e.original}"
            )
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"An unexpected error occurred: {str(e)}"
            )
        
        # --- (Req 2: Rule Engine) - Placeholder ---
        # In Phase 2, we will add this:
        # self.check_escalation_rules(db_alert)

        return db_alert

    # def check_escalation_rules(self, alert: Alert):
    #     print(f"Checking rules for alert: {alert.alert_id}")
    #     # ... logic to query recent alerts and apply rules ...
    #     pass

# --- (Req 8: Error Handling) ---
# Define custom exceptions
class AlertNotFoundError(HTTPException):
    def __init__(self, alert_id: int):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Alert with id {alert_id} not found."
        )