# File: src/intelligent_alert_system/services/alert_service.py (Updated)

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status

from src.intelligent_alert_system.crud import crud_alert
from src.intelligent_alert_system.schemas.alert import AlertCreate
from src.intelligent_alert_system.models.alert import Alert
# --- (Req 4: OOPS) Import the RuleEngine ---
from src.intelligent_alert_system.services.rule_engine import RuleEngine

# --- (Req 5: Trade-offs) ---
# > **Trade-off:** We are initializing the RuleEngine in the service.
# > This loads the rules from disk *once* when the service is created.
# > **Pro:** Very fast, rules are in memory.
# > **Con:** To change a rule, the entire API server must be restarted.
# > An alternative would be storing rules in a DB and adding a cache.
# > We are choosing the file-based method for simplicity per Req 2.

class AlertService:
    
    def __init__(self, db: Session):
        self.db = db
        # --- (Req 4: OOPS) ---
        # Instantiate the rule engine. This will load the rules.
        # We use a singleton pattern-like approach here.
        # A more advanced (Req 3) approach would be to make
        # RuleEngine a singleton and inject it.
        self.rule_engine = RuleEngine()

    def ingest_alert(self, *, alert_in: AlertCreate) -> Alert:
        """
        Main logic for ingesting a new alert.
        1. Saves to database
        2. Triggers rule engine for escalation
        """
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
        
        # --- (Req 2: Rule Engine Integration) ---
        # Now that the alert is saved as 'OPEN',
        # try to evaluate it for escalation.
        try:
            self.rule_engine.evaluate_escalation(self.db, db_alert)
        except Exception as e:
            # (Req 3: Fault Tolerance)
            # Log the rule engine failure, but DO NOT roll back
            # the alert creation. The alert is successfully ingested.
            print(f"!!! WARNING: Rule engine failed for {db_alert.alert_id}: {e}")
            # We don't re-raise, as the alert creation was successful.
            
        return db_alert
    

# --- (Req 8: Error Handling) ---
# Define custom exceptions
class AlertNotFoundError(HTTPException):
    def __init__(self, alert_id: int):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail=f"Alert with id {alert_id} not found."
        )    