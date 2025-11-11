# File: src/intelligent_alert_system/schemas/rule.py

from pydantic import BaseModel, Field
from typing import Dict, Optional

class EscalationRule(BaseModel):
    count: int = Field(..., description="Number of events to trigger escalation")
    window_mins: int = Field(..., description="Time window in minutes")
    group_by: str = Field(..., description="Metadata field to group alerts by, e.g., 'driver_id'")

class Rule(BaseModel):
    escalate_if: Optional[EscalationRule] = None
    auto_close_if: Optional[str] = None # We'll use this in Phase 3

# This model will represent the entire rules.json file
class RuleConfig(BaseModel):
    rules: Dict[str, Rule]

    @classmethod
    def from_dict(cls, d: Dict[str, Dict]):
        # A simple adapter to match the JSON structure to our model
        return cls(rules={key: Rule(**value) for key, value in d.items()})