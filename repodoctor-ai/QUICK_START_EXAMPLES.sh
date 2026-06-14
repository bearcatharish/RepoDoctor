#!/usr/bin/env bash
# Quick Start Guide - Copy & Paste Examples for Every Use Case

echo "RepoDoctor AI - Pluggable Repository Scanner"
echo "=============================================="
echo ""

# Example 1: Install from source (development)
echo "1️⃣  INSTALL FROM SOURCE (Development)"
echo "-----"
echo "git clone https://github.com/yourusername/repodoctor-ai.git"
echo "cd repodoctor-ai"
echo "python -m venv .venv"
echo "source .venv/bin/activate"
echo "pip install -e ."
echo ""

# Example 2: Use shell wrapper
echo "2️⃣  USE SHELL WRAPPER (Quick & Easy)"
echo "-----"
echo "cd /path/to/repodoctor-ai"
echo "./repodoctor.sh /path/to/target/repo"
echo "FORMAT=json ./repodoctor.sh /path/to/target/repo"
echo ""

# Example 3: Use Python wrapper
echo "3️⃣  USE PYTHON WRAPPER"
echo "-----"
echo "python ./repodoctor.py /path/to/target/repo --format markdown"
echo ""

# Example 4: CLI after install
echo "4️⃣  CLI COMMAND (After pip install -e .)"
echo "-----"
echo "repodoctor-ai --path /path/to/target/repo --format markdown --output report.md"
echo "repodoctor-ai --path /path/to/target/repo --format json"
echo ""

# Example 5: Docker
echo "5️⃣  DOCKER CONTAINER"
echo "-----"
echo "docker build -t repodoctor-ai:latest ."
echo "docker run -v /path/to/repo:/scan repodoctor-ai:latest --path /scan --format json"
echo ""

# Example 6: GitHub Actions
echo "6️⃣  GITHUB ACTIONS"
echo "-----"
echo "In your .github/workflows/scan.yml:"
echo ""
echo "  - uses: yourusername/repodoctor-ai@v1"
echo "    with:"
echo "      path: '.'"
echo "      fail-on-critical: 'true'"
echo ""

# Example 7: GitLab CI
echo "7️⃣  GITLAB CI"
echo "-----"
echo "In your .gitlab-ci.yml:"
echo ""
echo "  repodoctor:"
echo "    image: python:3.11"
echo "    script:"
echo "      - pip install repodoctor-ai"
echo "      - repodoctor-ai --path . --format json"
echo ""

# Example 8: Jenkins
echo "8️⃣  JENKINS"
echo "-----"
echo "In your Jenkinsfile:"
echo ""
echo "  sh 'pip install repodoctor-ai && repodoctor-ai --path . --format json'"
echo ""

# Example 9: Environment variables
echo "9️⃣  ENVIRONMENT VARIABLES"
echo "-----"
echo "export FORMAT=json"
echo "export OUTPUT_FILE=security-report.json"
echo "export FAIL_ON_CRITICAL=true"
echo "repodoctor-ai --path ."
echo ""

# Example 10: Multi-repo scan
echo "🔟 SCAN MULTIPLE REPOS"
echo "-----"
echo "for repo in /orgs/*/repos/*/; do"
echo "  echo \"Scanning \$repo...\""
echo "  ./repodoctor.sh \"\$repo\" --format json >> all-reports.json"
echo "done"
echo ""

echo "📖 Read More:"
echo "  - PLUGGABLE.md - Complete pluggability overview"
echo "  - PIPELINE_INTEGRATION.md - Detailed platform examples"
echo "  - DEPLOYMENT.md - Distribution and deployment options"
echo ""
