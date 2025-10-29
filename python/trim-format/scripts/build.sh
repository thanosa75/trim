#!/bin/bash
# Build the wheel package

set -e

echo "Building TRIM format wheel package..."
echo "======================================"
echo ""

cd "$(dirname "$0")/.."

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf dist/ build/ *.egg-info

# Build the wheel
echo "Building wheel..."
uv build

echo ""
echo "======================================"
echo "Build complete! Wheel file created in dist/"
ls -lh dist/