#!/bin/bash
# RepoDoctor AI - Shell script wrapper for easy pipeline integration
# Works in any environment: local, CI/CD, containers, etc.

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Defaults
TARGET_PATH="${1:-.}"
FORMAT="${FORMAT:-markdown}"
OUTPUT_FILE="${OUTPUT_FILE:-}"
FAIL_ON_CRITICAL="${FAIL_ON_CRITICAL:-true}"

# Help function
show_help() {
    cat <<EOF
RepoDoctor AI - Repository Security and Compliance Scanner

Usage: ./repodoctor.sh [TARGET_PATH] [OPTIONS]

Arguments:
  TARGET_PATH              Path to repository to scan (default: .)

Environment Variables:
  FORMAT                   Output format: markdown, json (default: markdown)
  OUTPUT_FILE             Output file path (default: auto-generated)
  FAIL_ON_CRITICAL        Exit with error on critical findings (default: true)
  PYTHON_VERSION          Python version to use (default: 3.11)

Examples:
  # Scan current directory
  ./repodoctor.sh

  # Scan specific repository
  ./repodoctor.sh /path/to/repo

  # Output as JSON
  FORMAT=json ./repodoctor.sh /path/to/repo

  # Save to file
  OUTPUT_FILE=report.md ./repodoctor.sh /path/to/repo

  # Don't fail on findings
  FAIL_ON_CRITICAL=false ./repodoctor.sh /path/to/repo

EOF
}

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--help)
            show_help
            exit 0
            ;;
        *)
            TARGET_PATH="$1"
            ;;
    esac
    shift
done

echo -e "${BLUE}🔍 RepoDoctor AI Scanner${NC}"
echo "Target: $TARGET_PATH"
echo "Format: $FORMAT"
echo ""

# Install if not present
if ! command -v repodoctor-ai &> /dev/null; then
    echo -e "${YELLOW}Installing repodoctor-ai...${NC}"
    python3 -m pip install --upgrade pip
    pip install repodoctor-ai
fi

# Generate output file name if not provided
if [ -z "$OUTPUT_FILE" ]; then
    OUTPUT_FILE="repodoctor-report.${FORMAT}"
fi

# Run scan
echo -e "${BLUE}Running scan...${NC}"
if repodoctor-ai --path "$TARGET_PATH" --format "$FORMAT" --output "$OUTPUT_FILE"; then
    RESULT=0
    echo -e "${GREEN}✅ Scan completed successfully${NC}"
else
    RESULT=$?
    echo -e "${RED}⚠️ Scan completed with findings${NC}"
fi

# Display results
echo ""
echo "Report saved to: $OUTPUT_FILE"

# Extract and display score
if [ "$FORMAT" = "markdown" ]; then
    SCORE=$(grep -oP 'Score: \K[0-9]+' "$OUTPUT_FILE" 2>/dev/null || echo "0")
    echo "Health Score: ${SCORE}/100"
    echo ""
    echo "Key findings:"
    grep -E "^\## \[(FAIL|WARN)" "$OUTPUT_FILE" | head -5 || true
else
    SCORE=$(python3 -c "import json; d=json.load(open('$OUTPUT_FILE')); print(d.get('score', 0))" 2>/dev/null || echo "0")
    echo "Health Score: ${SCORE}/100"
fi

echo ""

# Determine exit code
if [ "$FAIL_ON_CRITICAL" = "true" ] && [ "$RESULT" -ne 0 ]; then
    echo -e "${RED}❌ Critical findings detected - failing pipeline${NC}"
    exit 1
else
    echo -e "${GREEN}✅ Scan passed (or non-blocking)${NC}"
    exit 0
fi
