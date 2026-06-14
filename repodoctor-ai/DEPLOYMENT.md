# Deployment & Distribution Guide

This document explains how to make RepoDoctor AI available for different deployment scenarios.

## Option 1: PyPI Package (Recommended for Public Distribution)

### Publish to PyPI

1. Update version in `pyproject.toml`
2. Build distribution:
   ```bash
   pip install build
   python -m build
   ```
3. Install and validate:
   ```bash
   pip install dist/repodoctor_ai-*.whl
   repodoctor-ai --help
   ```
4. Upload to PyPI:
   ```bash
   pip install twine
   twine upload dist/*
   ```

### Users can then install globally:
```bash
pip install repodoctor-ai
repodoctor-ai --path /any/repo --format markdown
```

## Option 2: GitHub Releases (Easy for Private Repos)

1. Create GitHub release with binary attachments
2. Tag in git:
   ```bash
   git tag -a v0.1.0 -m "Release version 0.1.0"
   git push origin v0.1.0
   ```
3. Create release on GitHub and attach:
   - Wheel file: `repodoctor_ai-0.1.0-py3-none-any.whl`
   - Source tarball: `repodoctor_ai-0.1.0.tar.gz`
4. Document installation:
   ```bash
   pip install https://github.com/yourusername/repodoctor-ai/releases/download/v0.1.0/repodoctor_ai-0.1.0-py3-none-any.whl
   ```

## Option 3: Git + pip (Development/Private)

Direct install from GitHub repo:

```bash
pip install git+https://github.com/yourusername/repodoctor-ai.git
```

Pin to specific branch or tag:
```bash
pip install git+https://github.com/yourusername/repodoctor-ai.git@v0.1.0
pip install git+https://github.com/yourusername/repodoctor-ai.git@feature/custom-checks
```

## Option 4: Docker Image

### Build and Push to Docker Hub

```bash
docker build -t yourusername/repodoctor-ai:latest .
docker login
docker push yourusername/repodoctor-ai:latest
```

### Users run with:
```bash
docker run -v /repo:/scan yourusername/repodoctor-ai:latest --path /scan
```

### Or use in CI/CD:
```yaml
services:
  repodoctor:
    image: yourusername/repodoctor-ai:latest
    volumes:
      - ./:/scan
```

## Option 5: Standalone Binary (PyInstaller)

For maximum portability without Python requirement:

1. Install PyInstaller:
   ```bash
   pip install pyinstaller
   ```

2. Create binary:
   ```bash
   pyinstaller --onefile repodoctor_ai/cli.py --name repodoctor-ai
   ```

3. Distribute binary:
   ```bash
   cp dist/repodoctor-ai /usr/local/bin/  # or anywhere in PATH
   repodoctor-ai --path /any/repo
   ```

## Option 6: Pre-commit Hook

Users can integrate RepoDoctor into their local git workflow:

`.pre-commit-config.yaml`:
```yaml
repos:
  - repo: https://github.com/yourusername/repodoctor-ai
    rev: v0.1.0
    hooks:
      - id: repodoctor-ai
        name: RepoDoctor AI
        entry: repodoctor-ai
        language: python
        always_run: true
```

Users enable with:
```bash
pre-commit install
# Scanner runs on every commit
```

## Option 7: Homebrew (macOS/Linux)

Create Homebrew formula:

`Formula/repodoctor-ai.rb`:
```ruby
class RepodoctorAi < Formula
  include Language::Python::Virtualenv

  desc "AI-era repository security and compliance scanner"
  homepage "https://github.com/yourusername/repodoctor-ai"
  url "https://files.pythonhosted.org/packages/repodoctor_ai-0.1.0.tar.gz"
  sha256 "abc123..."

  depends_on "python@3.11"

  def install
    virtualenv_install_with_resources
  end

  test do
    system bin/"repodoctor-ai", "--help"
  end
end
```

Users install with:
```bash
brew install yourusername/repodoctor-ai/repodoctor-ai
```

## Option 8: Ansible Role (Infrastructure as Code)

`ansible/roles/repodoctor-ai/tasks/main.yml`:
```yaml
- name: Install RepoDoctor AI
  pip:
    name: repodoctor-ai
    state: latest

- name: Create scan scripts
  template:
    src: scan-repos.sh.j2
    dest: /usr/local/bin/scan-repos.sh
    mode: '0755'
```

Deploy to multiple systems:
```bash
ansible-playbook -i inventory.yml deploy-repodoctor.yml
```

---

## Universal Entrypoints (Pick One or More)

### CLI Entrypoint ✅ (Included)
```bash
repodoctor-ai --path . --format json --output report.json
```

### Environment Variables ✅ (Included)
```bash
export FORMAT=json
export OUTPUT_FILE=report.json
export FAIL_ON_CRITICAL=true
repodoctor-ai --path .
```

### Shell Script Wrapper ✅ (Included)
```bash
./repodoctor.sh /path/to/repo
FORMAT=json ./repodoctor.sh /path/to/repo
```

### Python Script Wrapper ✅ (Included)
```bash
python ./repodoctor.py /path/to/repo --format json
```

### Docker ✅ (Included)
```bash
docker run repodoctor-ai:latest --path /scan --format json
```

### GitHub Action ✅ (Included)
```yaml
- uses: yourusername/repodoctor-ai@v1
  with:
    path: '.'
```

---

## Testing Deployments

### Test pip installation
```bash
cd /tmp
python -m venv test-env
source test-env/bin/activate
pip install git+https://github.com/yourusername/repodoctor-ai.git
repodoctor-ai --path /path/to/repo
```

### Test Docker build
```bash
docker build -t test-repodoctor:latest .
docker run -v /path/to/repo:/scan test-repodoctor:latest
```

### Test in different pipelines
```bash
# GitHub Actions
gh workflow run scan.yml

# GitLab CI
gitlab-runner run-single --id 1

# Jenkins
curl -X POST http://localhost:8080/job/repodoctor/build
```

---

## Configuration Management

### Per-Organization Policies

Store default policies in central location:

```bash
# GitHub Organization
curl -s https://raw.githubusercontent.com/myorg/policies/main/repodoctor-policy.json > /etc/repodoctor/policy.json

# Terraform Registry
terraform registry config policy_url = "https://terraform-registry.example.com/v1/policies/repodoctor-default"
```

### Environment-Specific Thresholds

```bash
# Development (relaxed)
FAIL_ON_CRITICAL=false ./repodoctor.sh .

# Staging (strict)
FAIL_ON_CRITICAL=true ./repodoctor.sh .

# Production (zero-trust)
FAIL_THRESHOLD=low ./repodoctor.sh .  # Fail on info+
```

---

## Next Steps

1. Choose your primary distribution method (PyPI for public, Git for private)
2. Set up GitHub releases for each version
3. Publish Docker image to registry
4. Create GitHub Action wrapper
5. Document in your organization's developer guide
6. Add to internal package repositories (Artifactory, Nexus, etc.)
