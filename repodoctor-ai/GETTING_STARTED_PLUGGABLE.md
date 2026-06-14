# Getting Started: Making RepoDoctor AI Pluggable

This document answers your original questions and provides a clear path forward.

---

## ✅ Original Questions Answered

### Q1: "Will this new project be pluggable into any place?"

**Answer: YES - 100% pluggable**

✅ Language-agnostic - scans any code repository  
✅ Build-tool agnostic - no compilation or build steps required  
✅ Platform-agnostic - works on macOS, Linux, Windows, containers  
✅ CI/CD agnostic - integrates with GitHub Actions, GitLab CI, Jenkins, Azure Pipelines, Kubernetes, local scripts, Terraform, etc.  
✅ Zero external dependencies - Python stdlib only, works in any Python 3.10+ environment  

### Q2: "Can we make it as a Python script or something else so I can run it on pipeline on any project?"

**Answer: YES - Multiple ways (all included)**

| Method | Status | How |
|--------|--------|-----|
| **Python Package** | ✅ | `pip install -e .` then `repodoctor-ai --path <repo>` |
| **Python Script** | ✅ | `./repodoctor.py /path/to/repo` |
| **Shell Script** | ✅ | `./repodoctor.sh /path/to/repo` |
| **Docker** | ✅ | `docker run repodoctor-ai:latest --path /scan` |
| **GitHub Action** | ✅ | `uses: yourusername/repodoctor-ai@v1` |
| **CLI Command** | ✅ | `repodoctor-ai --path /repo --format json` |
| **Environment Variables** | ✅ | `FORMAT=json ./repodoctor.sh /repo` |

---

## 🚀 Quick Path to Production

### Option A: Minimal Setup (Fastest)
```bash
# 1. Install dependencies (one time)
cd /path/to/repodoctor-ai
source .venv/bin/activate

# 2. Use the shell wrapper on any project
./repodoctor.sh /path/to/any/repo --format markdown

# 3. Use in CI/CD (example for GitHub Actions)
```yaml
- run: pip install git+https://github.com/yourusername/repodoctor-ai.git
- run: repodoctor-ai --path . --format json
```

### Option B: Full Distribution (Production-Ready)
```bash
# 1. Publish to PyPI (or private registry)
python -m build && twine upload dist/*

# 2. Users install globally
pip install repodoctor-ai

# 3. Use in any project/pipeline
repodoctor-ai --path /any/repo --format json --output report.json
```

---

## 📁 Files Included for Pluggability

New files created (8 files total):

| File | Purpose | Use Case |
|------|---------|----------|
| `action.yml` | GitHub Actions wrapper | GitHub repositories |
| `Dockerfile` | Container image | Docker/Kubernetes/any containerized system |
| `repodoctor.sh` | Shell script wrapper | Any bash/zsh environment (Linux, macOS, WSL) |
| `repodoctor.py` | Python script wrapper | Python environments, IDE integration |
| `PLUGGABLE.md` | Pluggability guide | Understand all options |
| `PIPELINE_INTEGRATION.md` | Platform-specific examples | GitHub, GitLab, Jenkins, Azure, Kubernetes |
| `DEPLOYMENT.md` | Distribution methods | PyPI, GitHub, Docker, pre-commit, Homebrew |
| `QUICK_START_EXAMPLES.sh` | Copy-paste examples | Get started in 30 seconds |

---

## 🎯 Use Cases & Quickstarts

### Use Case 1: One-Time Code Audit
```bash
./repodoctor.sh /path/to/repo --format markdown
# Generates: repodoctor-report.markdown with findings
```

### Use Case 2: Team CI/CD (GitHub Actions)
```yaml
# .github/workflows/security-scan.yml
on: [push, pull_request]
jobs:
  scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: yourusername/repodoctor-ai@v1
```

### Use Case 3: Enterprise CI/CD (Jenkins)
```groovy
pipeline {
  stages {
    stage('RepoDoctor Scan') {
      steps {
        sh 'pip install repodoctor-ai'
        sh 'repodoctor-ai --path . --format json --output report.json'
      }
    }
  }
}
```

### Use Case 4: Kubernetes Compliance Scanning
```yaml
# cronjob.yaml - Run daily security scans
spec:
  schedule: "0 2 * * *"
  containers:
  - image: repodoctor-ai:latest
    args: ["--path", "/repo", "--format", "json"]
```

### Use Case 5: Local Development Pre-commit Hook
```bash
# Scan on every commit before push
cd /any/project
git clone https://github.com/yourusername/repodoctor-ai.git
./repodoctor-ai/repodoctor.sh . || exit 1  # Fails commit if critical findings
```

---

## 🔧 Common Scenarios

### "I want to scan my AWS project in Jenkins"
```groovy
sh 'pip install repodoctor-ai && repodoctor-ai --path . --format json'
```

### "I want to scan my Go microservice in GitLab CI"
```yaml
scan:
  image: python:3.11
  script: pip install repodoctor-ai && repodoctor-ai --path .
```

### "I want to scan all company repositories daily"
```bash
#!/bin/bash
for repo in /company/repos/*/; do
  echo "Scanning $repo..."
  ./repodoctor.sh "$repo" --format json >> /reports/$(date +%Y-%m-%d).json
done
```

### "I want to make it fail the pipeline on critical findings"
```bash
repodoctor-ai --path . --format json || exit 1
# Returns exit code 1 if critical/high findings found
```

### "I want custom policies per environment"
```bash
# Development (relaxed)
FAIL_ON_CRITICAL=false ./repodoctor.sh .

# Production (strict)
FAIL_ON_CRITICAL=true ./repodoctor.sh .
```

---

## 📊 Architecture Makes It Pluggable

### Why Zero Dependencies?
- Works in **air-gapped networks** (no package downloads)
- Works in **restricted environments** (no external APIs for scanning)
- Works in **containers** (minimal image size)
- Works in **serverless** (cold start performance)

### Why Modular?
- Each check is a pluggable function
- Easy to add custom checks
- Easy to disable/exclude specific checks
- Easy to adjust scoring/severity per organization

### Why Multiple Entry Points?
- CLI for command-line: `repodoctor-ai --path .`
- Python module for imports: `from repodoctor_ai import engine`
- Shell script for scripts: `./repodoctor.sh .`
- Docker for containers: `docker run repodoctor-ai`
- GitHub Action for workflows: `uses: repo@v1`

---

## 🚢 Deploy Now (3 Steps)

### Step 1: Choose Your Distribution Method
- **For public use:** Publish to PyPI
- **For private use:** Store on GitHub + use `pip install git+https://...`
- **For enterprise:** Host on Artifactory/Nexus + distribute via Ansible
- **For quick testing:** Just copy the code and `pip install -e .`

### Step 2: Add to Your CI/CD
Pick one example from [PIPELINE_INTEGRATION.md](PIPELINE_INTEGRATION.md) and copy-paste it:
- GitHub Actions: 5 lines in workflow file
- GitLab CI: 5 lines in `.gitlab-ci.yml`
- Jenkins: 2 lines in Jenkinsfile
- Manual: 1 bash command

### Step 3: Run and Monitor
```bash
./repodoctor.sh /any/repo  # See findings
repodoctor-ai --path . --format json > report.json  # Save for analysis
```

---

## 📈 Next Phase: Enhancement

Once deployed, consider:
1. **Policy Customization** - Create org-specific policies in `policies/` directory
2. **Custom Checks** - Add industry-specific controls
3. **Dashboard** - Aggregate reports across repositories
4. **Trend Analysis** - Track security improvements over time
5. **Alerting** - Send reports to Slack, email, etc.

---

## 🎓 Documentation Structure

| Document | Read If... |
|----------|-----------|
| [README.md](README.md) | You want a quick overview |
| [PLUGGABLE.md](PLUGGABLE.md) | You want to understand all pluggability options |
| [PIPELINE_INTEGRATION.md](PIPELINE_INTEGRATION.md) | You need platform-specific examples (GitHub, GitLab, Jenkins, etc.) |
| [DEPLOYMENT.md](DEPLOYMENT.md) | You want to distribute/package for your org |
| [QUICK_START_EXAMPLES.sh](QUICK_START_EXAMPLES.sh) | You want copy-paste examples for every use case |

---

## Summary

**RepoDoctor AI is fully pluggable and ready to integrate into any project and any pipeline:**

✅ **Language-agnostic** - scans Python, Node, Java, Go, .NET, etc.  
✅ **Build-tool agnostic** - no compilation needed  
✅ **Platform-agnostic** - GitHub Actions, GitLab CI, Jenkins, Azure, Kubernetes, local  
✅ **Environment-agnostic** - works anywhere Python 3.10+ runs  
✅ **Zero external dependencies** - Python stdlib only  

**10 ways to use it:**
1. Shell script wrapper
2. Python script wrapper  
3. CLI command
4. Python package install
5. Docker container
6. GitHub Action
7. GitLab CI
8. Jenkins pipeline
9. Azure Pipelines
10. Kubernetes CronJob

**Pick one, integrate in 5 minutes, and start scanning your repositories today!**

