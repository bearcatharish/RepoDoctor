from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, List

from .models import Check, Finding, ScanContext, ScanReport


DEFAULT_EXCLUDES = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "dist",
    "build",
    ".pytest_cache",
    ".mypy_cache",
    "coverage",
}


class RepoScanner:
    def __init__(self, checks: Iterable[Check]):
        self.checks = list(checks)

    def build_context(self, root: Path) -> ScanContext:
        files: List[Path] = []
        for path in root.rglob("*"):
            if not path.is_file():
                continue
            if any(part in DEFAULT_EXCLUDES for part in path.parts):
                continue
            files.append(path)
        return ScanContext(root=root, files=files)

    def scan(self, root: Path) -> ScanReport:
        context = self.build_context(root)
        findings: List[Finding] = []

        for check in self.checks:
            result = check.run(context)
            if isinstance(result, list):
                findings.extend(result)
            elif result is not None:
                findings.append(result)

        findings.sort(key=lambda f: (f.status.value, f.severity.value, f.check_id))
        return ScanReport(target=str(root), findings=findings)


def render_markdown(report: ScanReport) -> str:
    lines: List[str] = []
    lines.append("# RepoDoctor AI Report")
    lines.append("")
    lines.append(f"Target: {report.target}")
    lines.append(f"Score: {report.score()}/100")
    lines.append("")

    for finding in report.findings:
        lines.append(f"## [{finding.status.value.upper()}] {finding.title}")
        lines.append(f"- Check: {finding.check_id}")
        lines.append(f"- Severity: {finding.severity.value}")
        if finding.tags:
            lines.append(f"- Tags: {', '.join(finding.tags)}")
        lines.append(f"- Summary: {finding.summary}")
        if finding.evidence:
            lines.append("- Evidence:")
            for item in finding.evidence:
                lines.append(f"  - {item}")
        if finding.remediation:
            lines.append("- Remediation:")
            for item in finding.remediation:
                lines.append(f"  - {item}")
        lines.append("")

    return "\n".join(lines)


def render_json(report: ScanReport) -> str:
    payload = {
        "target": report.target,
        "score": report.score(),
        "findings": [
            {
                "check_id": item.check_id,
                "title": item.title,
                "status": item.status.value,
                "severity": item.severity.value,
                "summary": item.summary,
                "evidence": item.evidence,
                "remediation": item.remediation,
                "tags": item.tags,
            }
            for item in report.findings
        ],
    }
    return json.dumps(payload, indent=2)
