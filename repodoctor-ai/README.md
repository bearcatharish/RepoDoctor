# RepoDoctor AI

RepoDoctor AI is a new repository health and security scanner designed for modern codebases that use AI, cloud services, and external APIs.

It is built as a pluggable engine that checks your repository for risks across:

- Security and AI safety
- Data leakage and sensitive logging
- External API hardening
- Software supply chain and dependency posture
- Test and reliability maturity
- Cloud and infrastructure controls
- Architecture and code quality signals

## Controls Covered

The scanner maps to your requested control set, including:

- Secrets, CVEs, license compliance
- AuthN/AuthZ, SQL injection, XSS
- Dependency health, dependency pinning, supply chain security
- Unit tests, integration tests, coverage
- Logging, monitoring, alerting, OpenTelemetry
- Retry policies, timeouts, circuit breakers, health checks
- Key Vault usage, RBAC, managed identity
- IaC validation, container scan, SBOM
- PII detection, CJIS controls, tenant isolation, RLS validation
- API security, OpenAPI documentation
- Architecture patterns, code duplication, dead code, complexity
- N+1 queries, index validation, performance bottlenecks, caching
- Branch protections, PR reviews, commit signing, secret rotation
- Feature flags, rollback support, backup validation, DR readiness
- AI/LLM safety checks, cost optimization checks

## Quick Start

### Installation

**Option 1: Install from PyPI** (when published)
```bash
pip install repodoctor-ai
repodoctor-ai --path /path/to/repo --format markdown
```

**Option 2: Install from source (editable)**
```bash
git clone https://github.com/yourusername/repodoctor-ai.git
cd repodoctor-ai
python -m venv .venv
source .venv/bin/activate
pip install -e .
repodoctor-ai --path /path/to/repo --format markdown
```

**Option 3: Docker**
```bash
docker build -t repodoctor-ai:latest .
docker run -v /path/to/repo:/scan repodoctor-ai --path /scan
```

### Basic Usage

Scan a repository and output to stdout:
```bash
repodoctor-ai --path /path/to/repo --format markdown
```

Save reports to files:
```bash
repodoctor-ai --path /path/to/repo --format markdown --output report.md
repodoctor-ai --path /path/to/repo --format json --output report.json
```

Use environment variables:
```bash
export FORMAT=json
export OUTPUT_FILE=security-scan.json
repodoctor-ai --path /path/to/repo
```

## Notes on Detection

- Some controls are detected directly via static heuristics.
- Some controls are marked as warning when explicit implementation signals are missing.
- For high-assurance environments, integrate runtime scanners and cloud control-plane checks in CI/CD.

## 🔌 Pipeline Integration (Pluggable)

RepoDoctor AI is designed to be plugged into **any repository** and **any pipeline** with zero external dependencies (Python stdlib only).

### Supported Platforms

- **GitHub Actions** – Reusable workflow or direct CLI
- **GitLab CI** – Docker or pip install
- **Jenkins** – Declarative or Groovy
- **Azure Pipelines** – YAML tasks
- **Kubernetes** – CronJob or init container
- **Local CI/CD** – Shell scripts (bash, zsh)
- **Docker** – Container-based scanning
- **Any system with Python 3.10+** – Direct CLI

### Quick Integration Examples

**GitHub Actions:**
```yaml
- uses: yourusername/repodoctor-ai@v1
  with:
    path: '.'
    fail-on-critical: 'true'
```

**GitLab CI:**
```yaml
repodoctor:
  image: python:3.11
  script:
    - pip install repodoctor-ai
    - repodoctor-ai --path . --format json --output report.json
```

**Jenkins:**
```groovy
sh 'pip install repodoctor-ai && repodoctor-ai --path . --format json'
```

**Shell Script (any system):**
```bash
./repodoctor.sh /path/to/repo
FORMAT=json ./repodoctor.sh /path/to/repo
```

See [PIPELINE_INTEGRATION.md](PIPELINE_INTEGRATION.md) for complete examples and best practices for all major CI/CD platforms.

## Exit Codes (for CI/CD Gates)

- **0** – No critical findings (scan passed)
- **1** – Critical or high-severity findings detected (scan failed)

Use exit codes to gate deployments, block merges, or fail pipelines:

```bash
repodoctor-ai --path . || exit 1  # Fail on any findings
```

## Next Enhancements

- Add plugin adapters for Semgrep, Trivy, CodeQL, Gitleaks, and OSV.
- Add policy-as-code gates per environment (dev, stage, prod).
- Add provider modules for Azure, AWS, and GCP control-plane verification.
- Add trend history and diff reports between commits/PRs.
