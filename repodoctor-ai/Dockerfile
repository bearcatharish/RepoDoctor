FROM python:3.11-slim

LABEL org.opencontainers.image.title="RepoDoctor AI"
LABEL org.opencontainers.image.description="AI-era repository security and compliance scanner"
LABEL org.opencontainers.image.source="https://github.com/yourusername/repodoctor-ai"

RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY pyproject.toml setup.py* ./
COPY repodoctor_ai/ ./repodoctor_ai/

RUN pip install --no-cache-dir -e .

WORKDIR /scan

ENTRYPOINT ["repodoctor-ai"]
CMD ["--path", ".", "--format", "markdown"]
