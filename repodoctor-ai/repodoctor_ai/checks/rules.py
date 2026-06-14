from __future__ import annotations

import json
import re
from pathlib import Path
from typing import List, Sequence

from ..models import Check, Finding, ScanContext, Severity, Status

TEXT_EXTENSIONS = {
    ".py",
    ".js",
    ".ts",
    ".tsx",
    ".jsx",
    ".java",
    ".cs",
    ".go",
    ".rb",
    ".php",
    ".yml",
    ".yaml",
    ".json",
    ".md",
    ".tf",
    ".sql",
    ".env",
    ".xml",
    ".sh",
    ".properties",
}

SECRETS_REGEXES = [
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"gh[pousr]_[A-Za-z0-9_]{20,}"),
    re.compile(r"(?i)api[_-]?key\s*[:=]\s*['\"][A-Za-z0-9_\-]{16,}"),
    re.compile(r"(?i)secret\s*[:=]\s*['\"][A-Za-z0-9_\-]{12,}"),
]

PII_REGEXES = [
    re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    re.compile(r"\b\d{16}\b"),
    re.compile(r"\b[A-Z]{1,2}\d{6,8}\b"),
]


def _read_text(ctx: ScanContext, path: Path) -> str:
    cached = ctx.text_cache.get(path)
    if cached is not None:
        return cached

    try:
        if path.suffix.lower() not in TEXT_EXTENSIONS:
            data = ""
        else:
            data = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        data = ""

    ctx.text_cache[path] = data
    return data


def _find_files(ctx: ScanContext, names: Sequence[str]) -> List[Path]:
    lowered = {name.lower() for name in names}
    return [item for item in ctx.files if item.name.lower() in lowered]


def _grep(ctx: ScanContext, pattern: re.Pattern[str], limit: int = 10) -> List[str]:
    hits: List[str] = []
    for path in ctx.files:
        text = _read_text(ctx, path)
        if text and pattern.search(text):
            hits.append(str(path.relative_to(ctx.root)))
            if len(hits) >= limit:
                break
    return hits


def _keyword_presence(ctx: ScanContext, keywords: Sequence[str], limit: int = 8) -> List[str]:
    pattern = re.compile("|".join(re.escape(k) for k in keywords), re.IGNORECASE)
    return _grep(ctx, pattern, limit)


def _pass(check_id: str, title: str, summary: str, tags: Sequence[str], evidence: Sequence[str] | None = None) -> Finding:
    return Finding(
        check_id=check_id,
        title=title,
        status=Status.pass_,
        severity=Severity.info,
        summary=summary,
        evidence=list(evidence or []),
        tags=list(tags),
    )


def _warn(
    check_id: str,
    title: str,
    summary: str,
    tags: Sequence[str],
    severity: Severity = Severity.medium,
    evidence: Sequence[str] | None = None,
    remediation: Sequence[str] | None = None,
) -> Finding:
    return Finding(
        check_id=check_id,
        title=title,
        status=Status.warn,
        severity=severity,
        summary=summary,
        evidence=list(evidence or []),
        remediation=list(remediation or []),
        tags=list(tags),
    )


def _fail(
    check_id: str,
    title: str,
    summary: str,
    tags: Sequence[str],
    severity: Severity = Severity.high,
    evidence: Sequence[str] | None = None,
    remediation: Sequence[str] | None = None,
) -> Finding:
    return Finding(
        check_id=check_id,
        title=title,
        status=Status.fail,
        severity=severity,
        summary=summary,
        evidence=list(evidence or []),
        remediation=list(remediation or []),
        tags=list(tags),
    )


def _heuristic_control_check(
    check_id: str,
    title: str,
    tags: Sequence[str],
    required_signals: Sequence[str],
    context: ScanContext,
    severity: Severity = Severity.medium,
    remediation: Sequence[str] | None = None,
) -> Finding:
    hits = _keyword_presence(context, required_signals)
    if hits:
        return _pass(check_id, title, "Control signals found in repository.", tags, hits)
    return _warn(
        check_id,
        title,
        "No clear implementation signals found. Manual verification recommended.",
        tags,
        severity,
        remediation=remediation
        or ["Add explicit implementation and automated validation for this control."],
    )


def check_secrets(ctx: ScanContext) -> Finding:
    evidence: List[str] = []
    for path in ctx.files:
        text = _read_text(ctx, path)
        if not text:
            continue
        for regex in SECRETS_REGEXES:
            if regex.search(text):
                evidence.append(str(path.relative_to(ctx.root)))
                break
    if evidence:
        return _fail(
            "secrets",
            "Secrets Exposure",
            "Potential hardcoded secrets detected.",
            ["security", "secrets"],
            Severity.critical,
            evidence[:10],
            ["Move secrets to vault or environment variables.", "Rotate potentially exposed secrets immediately."],
        )
    return _pass("secrets", "Secrets Exposure", "No obvious hardcoded secret patterns found.", ["security", "secrets"])


def check_external_api_security(ctx: ScanContext) -> Finding:
    insecure_http = _grep(ctx, re.compile(r"http://(?!localhost|127\\.0\\.0\\.1)", re.IGNORECASE))
    api_calls = _keyword_presence(ctx, ["requests.get(", "requests.post(", "fetch(", "axios.get(", "httpClient.get("])
    timeout_or_retry = _keyword_presence(ctx, ["timeout", "AbortController", "CancellationToken", "retry", "backoff"])

    if insecure_http:
        return _fail(
            "api-security-external",
            "External API Security",
            "Insecure HTTP external endpoint usage detected.",
            ["api-security", "external-api"],
            Severity.high,
            insecure_http,
            ["Use HTTPS only.", "Validate certificates and enforce strict transport security."],
        )
    if api_calls and not timeout_or_retry:
        return _warn(
            "api-security-external",
            "External API Security",
            "External API calls found without visible timeout/retry safeguards.",
            ["api-security", "external-api"],
            Severity.medium,
            api_calls,
            ["Add explicit timeouts, retries with backoff, and circuit breaker behavior."],
        )
    return _pass(
        "api-security-external",
        "External API Security",
        "No obvious insecure external API usage patterns detected.",
        ["api-security", "external-api"],
    )


def check_sql_injection(ctx: ScanContext) -> Finding:
    pattern = re.compile(
        r"SELECT\s+.+\+|execute\(\s*f?['\"][^'\"]*\{|rawQuery\(",
        re.IGNORECASE,
    )
    hits = _grep(ctx, pattern)
    if hits:
        return _fail(
            "sql-injection",
            "SQL Injection",
            "Potential dynamic SQL construction detected.",
            ["security", "owasp"],
            Severity.high,
            hits,
            ["Use parameterized queries and prepared statements."],
        )
    return _pass("sql-injection", "SQL Injection", "No obvious SQL injection patterns found.", ["security", "owasp"])


def check_xss(ctx: ScanContext) -> Finding:
    hits = _keyword_presence(ctx, ["dangerouslySetInnerHTML", "innerHTML =", "v-html", "document.write("])
    if hits:
        return _warn(
            "xss",
            "Cross-Site Scripting",
            "Potential unsafe HTML rendering sink detected.",
            ["security", "owasp"],
            Severity.high,
            hits,
            ["Sanitize and encode untrusted content before rendering."],
        )
    return _pass("xss", "Cross-Site Scripting", "No obvious XSS sink patterns detected.", ["security", "owasp"])


def check_license_compliance(ctx: ScanContext) -> Finding:
    license_files = _find_files(ctx, ["LICENSE", "LICENSE.md", "LICENSE.txt"])
    if not license_files:
        return _warn(
            "license-compliance",
            "License Compliance",
            "No project license file found.",
            ["compliance", "legal"],
            Severity.high,
            remediation=["Add a LICENSE file and third-party license policy."],
        )

    policy_file = ctx.root / "policies" / "license_allowlist.json"
    if not policy_file.exists():
        return _warn(
            "license-compliance",
            "License Compliance",
            "License policy file is missing.",
            ["compliance", "legal"],
            Severity.medium,
            evidence=[str(license_files[0].relative_to(ctx.root))],
            remediation=["Add policies/license_allowlist.json and enforce it in CI."],
        )

    try:
        content = json.loads(policy_file.read_text(encoding="utf-8"))
    except Exception:
        return _warn(
            "license-compliance",
            "License Compliance",
            "License policy file is invalid JSON.",
            ["compliance", "legal"],
            Severity.medium,
        )

    allowed = len(content.get("allowed", []))
    denied = len(content.get("deny", []))
    return _pass(
        "license-compliance",
        "License Compliance",
        f"License policy detected with {allowed} allowed and {denied} denied entries.",
        ["compliance", "legal"],
        [str(policy_file.relative_to(ctx.root))],
    )


def check_dependency_health(ctx: ScanContext) -> Finding:
    manifests = _find_files(ctx, ["package.json", "requirements.txt", "Pipfile", "pyproject.toml", "Cargo.toml", "go.mod", "pom.xml"])
    lockfiles = _find_files(ctx, ["package-lock.json", "pnpm-lock.yaml", "yarn.lock", "Pipfile.lock", "poetry.lock", "Cargo.lock", "go.sum"])
    if manifests and not lockfiles:
        return _warn(
            "dependency-health",
            "Dependency Health",
            "Dependency manifests found without lockfile.",
            ["dependency", "supply-chain"],
            Severity.high,
            [str(item.relative_to(ctx.root)) for item in manifests[:10]],
            ["Commit lockfiles and use reproducible install commands."],
        )
    if not manifests:
        return _warn("dependency-health", "Dependency Health", "No known dependency manifests found.", ["dependency"], Severity.low)
    return _pass("dependency-health", "Dependency Health", "Dependency manifests and lockfiles detected.", ["dependency", "supply-chain"], [str(item.relative_to(ctx.root)) for item in lockfiles[:10]])


def check_cves(ctx: ScanContext) -> Finding:
    ci_files = [item for item in ctx.files if ".github" in item.parts and item.suffix in {".yml", ".yaml"}]
    evidence: List[str] = []
    for path in ci_files:
        text = _read_text(ctx, path).lower()
        if any(keyword in text for keyword in ["npm audit", "pip-audit", "osv", "trivy", "grype", "snyk", "dependabot", "codeql"]):
            evidence.append(str(path.relative_to(ctx.root)))

    if evidence:
        return _pass("cves", "CVE Management", "Vulnerability scanning signals found in CI workflows.", ["security", "dependency"], evidence[:10])
    return _warn("cves", "CVE Management", "No CVE/dependency scanning workflow signal detected.", ["security", "dependency"], Severity.high, remediation=["Add CodeQL, dependency audit, and container vulnerability scans in CI."])


def check_tests_and_coverage(ctx: ScanContext) -> List[Finding]:
    findings: List[Finding] = []
    unit_hits = _keyword_presence(ctx, ["pytest", "vitest", "jest", "xunit", "nunit", "unittest", "mocha"])
    integration_hits = _keyword_presence(ctx, ["integration", "e2e", "contract test"])
    coverage_hits = _keyword_presence(ctx, ["coverage", "codecov", "coverlet", "nyc"])

    if unit_hits:
        findings.append(_pass("unit-tests", "Unit Tests", "Unit testing signals detected.", ["quality", "tests"], unit_hits))
    else:
        findings.append(_warn("unit-tests", "Unit Tests", "No clear unit-testing setup detected.", ["quality", "tests"], Severity.high, remediation=["Add unit test framework and CI gate."]))

    if integration_hits:
        findings.append(_pass("integration-tests", "Integration Tests", "Integration test signals detected.", ["quality", "tests"], integration_hits))
    else:
        findings.append(_warn("integration-tests", "Integration Tests", "No clear integration test signals found.", ["quality", "tests"], Severity.medium, remediation=["Add integration test suite for critical flows."]))

    if coverage_hits:
        findings.append(_pass("coverage", "Coverage", "Coverage tooling signal detected.", ["quality", "tests"], coverage_hits))
    else:
        findings.append(_warn("coverage", "Coverage", "Coverage reporting/gating not detected.", ["quality", "tests"], Severity.medium, remediation=["Add coverage reports and thresholds in CI."]))

    return findings


def check_pii_detection(ctx: ScanContext) -> Finding:
    evidence: List[str] = []
    for path in ctx.files:
        text = _read_text(ctx, path)
        if not text:
            continue
        if any(regex.search(text) for regex in PII_REGEXES):
            evidence.append(str(path.relative_to(ctx.root)))
            if len(evidence) >= 10:
                break
    if evidence:
        return _warn(
            "pii-detection",
            "PII Detection",
            "Potential PII patterns detected in repository content.",
            ["privacy", "compliance"],
            Severity.high,
            evidence,
            ["Mask/redact PII and add DLP scanning in CI."],
        )
    return _pass("pii-detection", "PII Detection", "No obvious PII regex matches found.", ["privacy", "compliance"])


def check_ai_llm_safety(ctx: ScanContext) -> Finding:
    controls = _keyword_presence(ctx, ["prompt injection", "jailbreak", "content filter", "safety policy", "output guard", "red teaming", "system prompt"]) 
    if controls:
        return _pass("ai-llm-safety", "AI and LLM Safety Checks", "AI safety controls or documentation signals detected.", ["ai-security", "llm"], controls)
    return _warn(
        "ai-llm-safety",
        "AI and LLM Safety Checks",
        "No explicit AI safety controls detected.",
        ["ai-security", "llm"],
        Severity.high,
        remediation=["Add prompt-injection defenses, output filtering, model access controls, and safety tests."],
    )


def check_general_controls(ctx: ScanContext) -> List[Finding]:
    catalog = [
        ("authn-authz", "AuthN/AuthZ", ["authorize", "authentication", "oauth", "jwt", "rbac"], ["security", "identity"], Severity.high),
        ("logging", "Logging", ["logger", "structured log", "serilog", "winston", "loguru"], ["observability"], Severity.medium),
        ("monitoring", "Monitoring", ["prometheus", "grafana", "application insights", "datadog", "cloudwatch"], ["observability"], Severity.medium),
        ("alerting", "Alerting", ["alert", "pagerduty", "opsgenie", "monitor"], ["observability"], Severity.medium),
        ("retry-policies", "Retry Policies", ["retry", "backoff", "exponential"], ["reliability"], Severity.medium),
        ("timeouts", "Timeouts", ["timeout", "deadline", "AbortController", "CancellationToken"], ["reliability"], Severity.medium),
        ("circuit-breakers", "Circuit Breakers", ["circuit breaker", "hystrix", "resilience4j", "polly"], ["reliability"], Severity.medium),
        ("key-vault", "Key Vault Usage", ["key vault", "secret manager", "vault", "aws secrets manager"], ["security", "secrets"], Severity.high),
        ("rbac", "RBAC", ["rbac", "role-based", "role assignment"], ["security", "identity"], Severity.high),
        ("managed-identity", "Managed Identity", ["managed identity", "workload identity", "iam role"], ["cloud-security"], Severity.medium),
        ("iac-validation", "IaC Validation", ["terraform validate", "checkov", "tfsec", "bicep lint", "cfn-lint"], ["infrastructure", "security"], Severity.medium),
        ("container-scan", "Container Scan", ["trivy", "grype", "docker scan", "anchore"], ["container", "security"], Severity.medium),
        ("sbom", "SBOM", ["sbom", "cyclonedx", "spdx", "syft"], ["supply-chain"], Severity.medium),
        ("cjis", "CJIS Controls", ["cjis", "criminal justice", "fips 140", "audit trail"], ["compliance"], Severity.medium),
        ("tenant-isolation", "Tenant Isolation", ["tenant_id", "tenant isolation", "multitenant", "partition key"], ["multi-tenant", "security"], Severity.high),
        ("rls", "RLS Validation", ["row level security", "rls", "policy using"], ["data-security"], Severity.high),
        ("api-security", "API Security", ["rate limit", "csrf", "cors", "auth middleware", "api key"], ["api-security"], Severity.high),
        ("openapi", "OpenAPI Documentation", ["openapi", "swagger", "/openapi.json"], ["api-docs"], Severity.low),
        ("architecture-patterns", "Architecture Patterns", ["clean architecture", "hexagonal", "ddd", "cqrs"], ["architecture"], Severity.low),
        ("code-duplication", "Code Duplication", ["jscpd", "duplication", "clone detector"], ["quality"], Severity.low),
        ("dead-code", "Dead Code", ["unused", "dead code", "depcheck", "vulture"], ["quality"], Severity.low),
        ("complexity", "Complexity", ["cyclomatic", "complexity", "radon", "eslint complexity"], ["quality"], Severity.low),
        ("n-plus-one", "N+1 Queries", ["n+1", "include(", "select_related", "joinedload", "eager"], ["performance", "database"], Severity.medium),
        ("index-validation", "Index Validation", ["create index", "index", "analyze", "explain"], ["database", "performance"], Severity.medium),
        ("performance", "Performance Bottlenecks", ["profiling", "benchmark", "performance test"], ["performance"], Severity.medium),
        ("caching", "Caching", ["cache", "redis", "memory cache", "cdn"], ["performance"], Severity.low),
        ("branch-protections", "Branch Protections", ["branch protection", "required status checks", "CODEOWNERS"], ["governance", "git"], Severity.medium),
        ("pr-reviews", "PR Reviews", ["pull_request_template", "review required", "codeowners"], ["governance", "git"], Severity.medium),
        ("commit-signing", "Commit Signing", ["verified", "gpg", "sigstore", "cosign"], ["governance", "git"], Severity.medium),
        ("secret-rotation", "Secret Rotation", ["rotate", "rotation", "expiry", "key rotation"], ["security", "secrets"], Severity.medium),
        ("supply-chain", "Supply Chain Security", ["slsa", "provenance", "dependency review", "signed artifact"], ["supply-chain"], Severity.high),
        ("dependency-pinning", "Dependency Pinning", ["pin", "exact version", "~", "=="], ["dependency"], Severity.medium),
        ("opentelemetry", "OpenTelemetry", ["opentelemetry", "otel", "traceparent"], ["observability"], Severity.medium),
        ("health-checks", "Health Checks", ["/health", "liveness", "readiness", "healthcheck"], ["reliability"], Severity.low),
        ("feature-flags", "Feature Flags", ["feature flag", "launchdarkly", "unleash"], ["release"], Severity.low),
        ("rollback", "Rollback Support", ["rollback", "blue green", "canary"], ["release"], Severity.medium),
        ("backup-validation", "Backup Validation", ["backup", "restore test", "snapshot"], ["resilience"], Severity.medium),
        ("dr-readiness", "DR Readiness", ["disaster recovery", "dr", "rto", "rpo"], ["resilience"], Severity.medium),
        ("cost-optimization", "Cost Optimization Checks", ["cost", "budget", "rightsizing", "autoscale", "finops"], ["cost"], Severity.low),
    ]

    findings: List[Finding] = []
    for check_id, title, signals, tags, severity in catalog:
        findings.append(
            _heuristic_control_check(
                check_id,
                title,
                tags,
                signals,
                ctx,
                severity,
            )
        )
    return findings


def build_rule_checks() -> List[Check]:
    return [
        Check("secrets", "Secrets Exposure", "security", ["secrets"], check_secrets),
        Check("cves", "CVE Management", "security", ["dependency", "cve"], check_cves),
        Check("license-compliance", "License Compliance", "compliance", ["license"], check_license_compliance),
        Check("authn-authz", "AuthN/AuthZ", "security", ["identity"], lambda ctx: _heuristic_control_check("authn-authz", "AuthN/AuthZ", ["security", "identity"], ["authorize", "authentication", "oauth", "jwt", "rbac"], ctx, Severity.high)),
        Check("sql-injection", "SQL Injection", "security", ["owasp"], check_sql_injection),
        Check("xss", "XSS", "security", ["owasp"], check_xss),
        Check("dependency-health", "Dependency Health", "security", ["dependency"], check_dependency_health),
        Check("tests-and-coverage", "Tests and Coverage", "quality", ["tests"], check_tests_and_coverage),
        Check("external-api-security", "External API Security", "security", ["api"], check_external_api_security),
        Check("pii-detection", "PII Detection", "compliance", ["privacy"], check_pii_detection),
        Check("ai-llm-safety", "AI LLM Safety", "security", ["ai", "llm"], check_ai_llm_safety),
        Check("general-controls", "General Controls", "governance", ["reliability", "compliance"], check_general_controls),
    ]
