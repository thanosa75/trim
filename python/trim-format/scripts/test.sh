#!/bin/bash
# Run the test suite

set -e

echo "Running TRIM format test suite..."
echo "=================================="
echo ""

cd "$(dirname "$0")/.."

# Run pytest with coverage
uv run pytest tests/ -v --tb=short

echo ""
echo "=================================="
echo "All tests passed!"