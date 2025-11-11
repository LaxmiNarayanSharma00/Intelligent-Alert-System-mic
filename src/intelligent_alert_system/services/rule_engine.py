# File: src/intelligent_alert_system/services/rule_engine.py

import json
from pathlib import Path
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Optional
from src.intelligent_alert_system.schemas.rule import RuleConfig, Rule
from src.intelligent_alert_system.models.alert import Alert, AlertStatus
from src.intelligent_alert_system.crud import crud_alert

# --- (Req 4: OOPS) ---
# This class encapsulates all logic for loading and evaluating rules.

class RuleEngine:
    def __init__(self, rules_path: Path = Path("data/rules.json")):
        self.config: RuleConfig = self._load_rules(rules_path)

    def _load_rules(self, rules_path: Path) -> RuleConfig:
        """
        Loads rules from the JSON file on startup.
        (Req 8: Error Handling)
        """
        try:
            with open(rules_path, 'r') as f:
                rules_data = json.load(f)
            
            # Validate the loaded rules against our Pydantic schema
            return RuleConfig.from_dict(rules_data)
        except FileNotFoundError:
            print(f"!!! CRITICAL: Rules file not found at {rules_path}")
            # In production, you might want to raise a SystemExit
            return RuleConfig(rules={}) # Return empty config
        except json.JSONDecodeError:
            print(f"!!! CRITICAL: Failed to parse {rules_path}. Invalid JSON.")
            return RuleConfig(rules={})
        except Exception as e:
            print(f"!!! CRITICAL: Error loading rules: {e}")
            return RuleConfig(rules={})

    def get_rule_for_alert(self, alert: Alert) -> Optional[Rule]:
        """Gets the matching rule for a given alert's source_type."""
        return self.config.rules.get(alert.source_type)

    def evaluate_escalation(self, db: Session, alert: Alert):
        """
        Checks if an alert should be escalated based on defined rules.
        """
        rule = self.get_rule_for_alert(alert)
        
        # If no rule or no escalation rule, do nothing.
        if not rule or not rule.escalate_if:
            return

        escalation_rule = rule.escalate_if
        
        # (Req 8) Check if the metadata key (e.g., 'driver_id') exists
        group_by_key = escalation_rule.group_by
        entity_id = alert.event_data.get(group_by_key)
        
        if not entity_id:
            # Cannot group, so cannot escalate.
            print(f"Warning: Rule for {alert.source_type} exists, but "
                  f"'{group_by_key}' not found in metadata for {alert.alert_id}")
            return

        # Define the time window for the query
        cutoff_time = datetime.now(timezone.utc) - timedelta(minutes=escalation_rule.window_mins)

        # Get the count of recent similar alerts
        try:
            # --- (Req 2: Cost Estimation) ---
            # This is the critical query. It must be fast.
            recent_alert_count = crud_alert.get_recent_alert_count_for_entity(
                db=db,
                source_type=alert.source_type,
                entity_id=entity_id,
                group_by_key=group_by_key,
                window_start=cutoff_time
            )

            # Check if escalation condition is met (count includes the new alert)
            if recent_alert_count >= escalation_rule.count:
                print(f"--- ESCALATION: Alert {alert.alert_id} for {entity_id} "
                      f"met threshold ({recent_alert_count} >= {escalation_rule.count}) ---")
                
                reason = (
                    f"Escalation rule met: {recent_alert_count} "
                    f"events in {escalation_rule.window_mins} minutes."
                )              
                
                # Update the alert status
                crud_alert.update_alert_status(
                    db=db,
                    alert=alert,
                    status=AlertStatus.ESCALATED,
                    reason=reason
                )
        
        except Exception as e:
            # (Req 3: Fault Tolerance)
            # Log the error but don't crash the ingestion.
            # The alert is already saved as 'OPEN'.
            print(f"Error during rule evaluation for {alert.alert_id}: {e}")
            db.rollback()