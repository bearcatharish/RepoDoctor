# RepoDoctor AI - Pipeline Integration Guide

This guide shows how to integrate RepoDoctor AI into any CI/CD pipeline or workflow for automated repository scanning.

## Installation Options

### 1. PyPI Package (Recommended)

```bash
pip install repodoctor-ai
```

Once installed, use the `repodoctor-ai` CLI command directly.

### 2. Docker Image

Build the Docker image:

```bash
docker build -t repodoctor-ai:latest .
```

Run in container:

```bash
docker run -v /path/to/repo:/scan repodoctor-ai:latest --path /scan --format markdown
```

### 3. Standalone Scripts

Use the provided shell or Python wrappers without installation:

```bash
./repodoctor.sh /path/to/repo
# or
python ./repodoctor.py /path/to/repo
```

---

## Pipeline Integration Examples

### GitHub Actions

#### Option A: Using Reusable Workflow (Recommended)

In your repository's `.github/workflows/scan.yml`:

```yaml
name: Repository Health Scan
on: [push, pull_request]

jobs:
  scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Run RepoDoctor AI
        uses: yourusername/repodoctor-ai@v1
        with:
          path: '.'
          format: 'markdown'
          fail-on-critical: 'true'
```

#### Option B: Direct CLI in Workflow

```yaml
name: Repository Health Scan
on: [push, pull_request]

jobs:
  scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      
      - name: Install and run RepoDoctor AI
        run: |
          pip install repodoctor-ai
          repodoctor-ai --path . --format markdown --output report.md
      
      - name: Upload report
        uses: actions/upload-artifact@v4
        if: always()
        with:
          name: repodoctor-report
          path: report.md
      
      - name: Comment PR with report
        if: github.event_name == 'pull_request'
        uses: actions/github-script@v7
        with:
          script: |
            const fs = require('fs');
            const report = fs.readFileSync('report.md', 'utf8');
            github.rest.issues.createComment({
              issue_number: context.issue.number,
              owner: context.repo.owner,
              repo: context.repo.repo,
              body: report
            });
```

---

### GitLab CI

`.gitlab-ci.yml`:

```yaml
stages:
  - scan

repodoctor:
  stage: scan
  image: python:3.11
  script:
    - pip install repodoctor-ai
    - repodoctor-ai --path . --format markdown --output report.md
  artifacts:
    reports:
      sast: report.json
    paths:
      - report.md
    expire_in: 30 days
  allow_failure: false
```

---

### Jenkins

`Jenkinsfile`:

```groovy
pipeline {
    agent any
    
    stages {
        stage('RepoDoctor Scan') {
            steps {
                sh '''
                    python3 -m pip install repodoctor-ai
                    repodoctor-ai --path . --format json --output report.json
                '''
            }
        }
    }
    
    post {
        always {
            archiveArtifacts artifacts: 'report.json', allowEmptyArchive: true
        }
        failure {
            echo 'Critical security findings detected!'
        }
    }
}
```

---

### Azure Pipelines

`azure-pipelines.yml`:

```yaml
trigger:
  - main

pool:
  vmImage: 'ubuntu-latest'

steps:
  - task: UsePythonVersion@0
    inputs:
      versionSpec: '3.11'

  - script: |
      python -m pip install --upgrade pip
      pip install repodoctor-ai
      repodoctor-ai --path $(Build.SourcesDirectory) --format markdown --output report.md
    displayName: 'Run RepoDoctor AI'

  - task: PublishBuildArtifacts@1
    condition: always()
    inputs:
      pathToPublish: 'report.md'
      artifactName: 'repodoctor-report'
```

---

### Kubernetes (Init Container / CronJob)

`cronjob.yaml`:

```yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: repodoctor-scan
spec:
  schedule: "0 2 * * *"  # Daily at 2 AM
  jobTemplate:
    spec:
      template:
        spec:
          containers:
          - name: repodoctor
            image: repodoctor-ai:latest
            args:
              - "--path"
              - "/repo"
              - "--format"
              - "json"
              - "--output"
              - "/reports/report.json"
            volumeMounts:
            - name: repo
              mountPath: /repo
            - name: reports
              mountPath: /reports
          volumes:
          - name: repo
            gitRepo:
              repository: "https://github.com/yourusername/yourrepo"
          - name: reports
            persistentVolumeClaim:
              claimName: repodoctor-reports
          restartPolicy: OnFailure
```

---

### Terraform

Use as a `null_resource` provisioner:

```hcl
resource "null_resource" "run_repodoctor" {
  provisioners "local-exec" {
    command = "pip install repodoctor-ai && repodoctor-ai --path ${var.repo_path} --format json --output report.json"
  }
}

output "scan_report" {
  value = file("${path.module}/report.json")
}
```

---

### Docker Compose

`docker-compose.yml`:

```yaml
version: '3.8'

services:
  repodoctor-scan:
    build: .
    volumes:
      - ./:/scan
      - ./reports:/reports
    command: >
      --path /scan
      --format markdown
      --output /reports/report.md
```

Run: `docker-compose up`

---

### Shell Script (Local or Any Pipeline)

```bash
#!/bin/bash
set -e

# Clone or navigate to repo
cd /path/to/repo

# Run scan
./repodoctor.sh . \
  --format markdown

# Exit with appropriate code
if grep -q "\[FAIL\]" repodoctor-report.markdown; then
    echo "Security issues detected!"
    exit 1
fi
```

---

## Environment Variable Configuration

Control behavior via environment variables in any pipeline:

```bash
# Output format
export FORMAT=json  # or 'markdown'

# Save to specific file
export OUTPUT_FILE=security-report.md

# Fail on critical findings (pipeline gate)
export FAIL_ON_CRITICAL=true  # or 'false'

# Then run
repodoctor-ai --path .
```

---

## Output and Integration

### CI/CD Gates

Fail the pipeline on findings:

```bash
# Exit 1 if critical findings exist
repodoctor-ai --path . || exit 1

# Or use bash strict mode
set -e && repodoctor-ai --path . && set +e
```

### Post-Processing

**Parse JSON output for metrics:**

```bash
repodoctor-ai --path . --format json --output report.json

SCORE=$(jq '.score' report.json)
CRITICAL=$(jq '[.findings[] | select(.severity=="critical")] | length' report.json)

echo "Score: $SCORE/100"
echo "Critical Findings: $CRITICAL"

# Fail if critical findings found
[ "$CRITICAL" -gt 0 ] && exit 1
```

**Send report to external system:**

```bash
repodoctor-ai --path . --format json --output report.json

# Upload to S3
aws s3 cp report.json s3://my-bucket/reports/

# Send to monitoring tool
curl -X POST https://monitoring.example.com/reports \
  -d @report.json
```

**Comment on pull requests (GitHub):**

```bash
repodoctor-ai --path . --format markdown --output report.md

# Comment via GitHub API
gh pr comment --body-file report.md
```

---

## Best Practices

1. **Run on every PR and commit** - Catch issues early
2. **Store historical reports** - Track trends over time
3. **Set thresholds** - Fail on critical or high severity
4. **Integrate with dashboards** - Visualize health metrics
5. **Gate releases** - Require passing scan before production
6. **Cache results** - Avoid redundant scans in same commit
7. **Version the scanner** - Pin to specific release for reproducibility

---

## Troubleshooting

### "Command not found: repodoctor-ai"

Install the package:
```bash
pip install repodoctor-ai
```

### Permission denied on shell scripts

Make executable:
```bash
chmod +x repodoctor.sh repodoctor.py
```

### Docker build fails

Ensure Dockerfile is in repo root and has correct Python version

### Reports not generated

Check path exists and is readable:
```bash
ls -la /path/to/repo
repodoctor-ai --path /path/to/repo --format markdown
```

---

## Next Steps

- Integrate into your CI/CD platform using examples above
- Set policy thresholds for your organization
- Add custom checks via plugins (coming soon)
- Automate report distribution to stakeholders
