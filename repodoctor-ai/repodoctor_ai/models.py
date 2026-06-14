from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Dict, List


class Severity(str, Enum):
    critical = "critical"
    high = "high"
    medium = "medium"
    low = "low"
    info = "info"


class Status(str, Enum):
    pass_ = "pass"
    warn = "warn"
    fail = "fail"
    info = "info"


@dataclass
class Finding:
    check_id: str
    title: str
    status: Status
    severity: Severity
    summary: str
    evidence: List[str] = field(default_factory=list)
    remediation: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)


@dataclass
class Check:
    check_id: str
    title: str
    category: str
    tags: List[str]
    run: callable


@dataclass
class ScanContext:
    root: Path
    files: List[Path]
    text_cache: Dict[Path, str] = field(default_factory=dict)


@dataclass
class ScanReport:
    target: str
    findings: List[Finding]

    def score(self) -> int:
        penalty = 0
        weights = {
            Severity.critical: 25,
            Severity.high: 15,
            Severity.medium: 8,
            Severity.low: 3,
            Severity.info: 0,
        }
        for finding in self.findings:
            if finding.status in {Status.fail, Status.warn}:
                penalty += weights[finding.severity]
        return max(0, 100 - min(100, penalty))
