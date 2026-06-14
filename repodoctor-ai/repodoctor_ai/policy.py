import json
from pathlib import Path
from typing import Optional

from .models import Severity, Status


DEFAULT_POLICY = {
    "fail_on": {
        "critical": 1,
        "high": 5,
        "medium": 10,
    },
    "exclude_checks": [],
    "exclude_tags": [],
}


class Policy:
    def __init__(self, policy_dict: dict | None = None):
        self.policy = policy_dict or DEFAULT_POLICY

    @staticmethod
    def load_from_file(path: Path) -> "Policy":
        try:
            content = json.loads(path.read_text(encoding="utf-8"))
            return Policy(content)
        except Exception:
            return Policy()

    def should_fail(self, findings: list) -> bool:
        """Check if any finding violates the policy thresholds."""
        critical_count = sum(
            1
            for f in findings
            if f.severity == Severity.critical and f.status == Status.fail
        )
        high_count = sum(
            1
            for f in findings
            if f.severity == Severity.high and f.status == Status.fail
        )
        medium_count = sum(
            1
            for f in findings
            if f.severity == Severity.medium and f.status == Status.fail
        )

        fail_on = self.policy.get("fail_on", {})
        return (
            critical_count >= fail_on.get("critical", 1)
            or high_count >= fail_on.get("high", 5)
            or medium_count >= fail_on.get("medium", 10)
        )

    def is_check_excluded(self, check_id: str, tags: list) -> bool:
        """Check if a finding is excluded by policy."""
        excluded_checks = self.policy.get("exclude_checks", [])
        excluded_tags = self.policy.get("exclude_tags", [])

        if check_id in excluded_checks:
            return True

        return any(tag in excluded_tags for tag in tags)
