# File: src/intelligent_alert_system/workers/tasks.py

from datetime import datetime, timedelta, timezone
from .celery_app import celery_app
from src.intelligent_alert_system.db.session import SessionLocal
from src.intelligent_alert_system.crud import crud_alert
from src.intelligent_alert_system.services.rule_engine import RuleEngine
from src.intelligent_alert_system.models.alert import AlertStatus

# --- Configurable settings for the job ---
BATCH_SIZE = 100
ALERT_EXPIRY_DAYS = 7  # (Functional Req: "Alerts expire after a defined time")

@celery_app.task(name="run_auto_close_job")
def run_auto_close_job():
    """
    (Req 3) This is our main background job.
    It scans for alerts to auto-close based on rules or expiry.
    
    (Req 3: Idempotency)
    This task is idempotent. If it runs twice, the second run will
    not find the alerts the first run just closed, so no harm is done.
    """
    print(f"--- [BG Job] Starting auto-close job at {datetime.now(timezone.utc)} ---")
    
    db = SessionLocal()
    rule_engine = RuleEngine() # Loads rules once
    
    processed_count = 0
    closed_count = 0
    skip = 0

    try:
        while True:
            # (Req 2) Process in batches to keep memory usage low
            alerts = crud_alert.get_alerts_for_auto_close(
                db=db, skip=skip, limit=BATCH_SIZE
            )
            
            if not alerts:
                # No more alerts to process
                break
            
            print(f"[BG Job] Processing batch of {len(alerts)} alerts...")
            
            for alert in alerts:
                processed_count += 1
                should_close = False
                reason = ""
                
                # (Req 8: Error Handling)
                # Handle errors per-alert, so one bad alert
                # doesn't crash the entire batch.
                try:
                    # 1. Check for time-based expiry
                    expiry_cutoff = datetime.now(timezone.utc) - timedelta(days=ALERT_EXPIRY_DAYS)
                    if alert.timestamp.replace(tzinfo=timezone.utc) < expiry_cutoff:
                        should_close = True
                        reason = f"Alert expired after {ALERT_EXPIRY_DAYS} days."
                    
                    # 2. Check for rule-based auto-closure
                    if not should_close:
                        rule = rule_engine.get_rule_for_alert(alert)
                        if rule and rule.auto_close_if:
                            condition_key = rule.auto_close_if  # e.g., "document_valid"
                            
                            if alert.event_data and alert.event_data.get(condition_key):
                                # e.g., if event_data contains {"document_valid": true}
                                should_close = True
                                reason = f"Condition met: {condition_key}"

                    if should_close:
                        crud_alert.update_alert_status(
                            db=db,
                            alert=alert,
                            status=AlertStatus.AUTO_CLOSED,
                            reason=reason
                        )
                        print(f"[BG Job] Auto-closed {alert.alert_id}. Reason: {reason}")
                        closed_count += 1
                
                except Exception as e:
                    print(f"!!! [BG Job] Error processing {alert.alert_id}: {e}")
                    # Log and continue to the next alert
            
            skip += BATCH_SIZE
        
    finally:
        db.close()

    print(f"--- [BG Job] Finished. Processed: {processed_count}, Closed: {closed_count} ---")
    return f"Processed: {processed_count}, Closed: {closed_count}"