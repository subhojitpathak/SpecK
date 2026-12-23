"""Team Standard: Supervisor orchestration for QAAssistant.
"""
from typing import Dict, Any


class Supervisor:
    def __init__(self, groundedness_threshold: float = 0.5):
        self.groundedness_threshold = groundedness_threshold

    def review(self, result: Dict[str, Any]) -> Dict[str, Any]:
        grounded = result.get("groundedness", 0.0)
        evidence = result.get("evidence", [])
        if not evidence:
            return {"action": "escalate", "reason": "no_evidence"}
        if grounded < self.groundedness_threshold:
            return {"action": "escalate", "reason": f"low_groundedness:{grounded:.2f}"}
        return {"action": "accept", "reason": "ok"}
