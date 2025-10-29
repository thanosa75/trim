#!/bin/bash
# Run tests and build if tests pass

set -e

echo "TRIM Format - Test and Build"
echo "============================="
echo ""

cd "$(dirname "$0")/.."

# Run tests first
echo "Step 1: Running tests..."
./scripts/test.sh

echo ""
echo "Step 2: Building package..."
./scripts/build.sh

echo ""
echo "============================="
echo "✓ Tests passed and package built successfully!"