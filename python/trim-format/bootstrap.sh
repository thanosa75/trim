#!/usr/bin/env bash
set -e

# TRIM Format Bootstrap Script
# Creates a new project with trim-format CLI tools

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Check if project folder argument is provided
if [ $# -eq 0 ]; then
    print_error "No project folder specified"
    echo "Usage: $0 <project-folder>"
    echo ""
    echo "Example: $0 my-trim-project"
    exit 1
fi

PROJECT_FOLDER="$1"

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    print_error "uv is not installed. Please install it first:"
    echo "  curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

print_info "Creating project folder: $PROJECT_FOLDER"
mkdir -p "$PROJECT_FOLDER"
cd "$PROJECT_FOLDER"

# Initialize uv project
print_info "Initializing uv environment..."
uv venv

# Activate virtual environment
print_info "Activating virtual environment..."
source .venv/bin/activate

# Build the wheel from the trim-format directory
print_info "Building trim-format wheel..."
cd "$SCRIPT_DIR"
uv build

# Find the built wheel
WHEEL_FILE=$(ls -t dist/*.whl 2>/dev/null | head -n 1)

if [ -z "$WHEEL_FILE" ]; then
    print_error "Failed to find built wheel file"
    exit 1
fi

print_info "Found wheel: $WHEEL_FILE"

# Go back to project folder and install the wheel
cd "$PROJECT_FOLDER"
print_info "Installing trim-format from wheel..."
uv pip install "$SCRIPT_DIR/$WHEEL_FILE"

# Create the CLI tool script
print_info "Creating CLI tool: trim-cli"
cat > trim-cli << 'EOF'
#!/usr/bin/env python3
"""
TRIM Format CLI Tool
Converts between JSON and TRIM formats
"""
import sys
import argparse
import hashlib
from pathlib import Path

try:
    import trim_format as trim
except ImportError:
    print("Error: trim-format package not found. Please run bootstrap.sh first.", file=sys.stderr)
    sys.exit(1)


def calculate_md5(file_path):
    """Calculate MD5 hash of a file"""
    md5_hash = hashlib.md5()
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b""):
            md5_hash.update(chunk)
    return md5_hash.hexdigest()


def display_metrics(input_path, output_path):
    """Display conversion metrics"""
    # Get file sizes
    input_size = input_path.stat().st_size
    output_size = output_path.stat().st_size
    
    # Calculate efficiency
    if input_size > 0:
        size_diff = output_size - input_size
        efficiency = (size_diff / input_size) * 100
        if efficiency < 0:
            efficiency_str = f"{abs(efficiency):.2f}% reduction"
        elif efficiency > 0:
            efficiency_str = f"{efficiency:.2f}% increase"
        else:
            efficiency_str = "0.00% (no change)"
    else:
        efficiency_str = "N/A (empty input)"
    
    # Calculate MD5 hashes
    input_md5 = calculate_md5(input_path)
    output_md5 = calculate_md5(output_path)
    
    # Display metrics
    print("\n" + "=" * 60)
    print("CONVERSION METRICS")
    print("=" * 60)
    print(f"Input File:       {input_path}")
    print(f"  Size:           {input_size:,} bytes")
    print(f"  MD5:            {input_md5}")
    print()
    print(f"Output File:      {output_path}")
    print(f"  Size:           {output_size:,} bytes")
    print(f"  MD5:            {output_md5}")
    print()
    print(f"Efficiency:       {efficiency_str}")
    print("=" * 60 + "\n")


def json_to_trim_cmd(args):
    """Convert JSON file to TRIM format"""
    input_path = Path(args.input)
    output_path = Path(args.output)
    
    if not input_path.exists():
        print(f"Error: Input file '{input_path}' not found", file=sys.stderr)
        sys.exit(1)
    
    try:
        # Read JSON file
        with open(input_path, 'r', encoding='utf-8') as f:
            json_content = f.read()
        
        # Convert to TRIM
        trim_content = trim.json_to_trim(json_content)
        
        # Write TRIM file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(trim_content)
        
        print(f"✓ Converted {input_path} → {output_path}")
        
        # Display metrics
        display_metrics(input_path, output_path)
        
    except Exception as e:
        print(f"Error converting JSON to TRIM: {e}", file=sys.stderr)
        sys.exit(1)


def trim_to_json_cmd(args):
    """Convert TRIM file to JSON format"""
    input_path = Path(args.input)
    output_path = Path(args.output)
    
    if not input_path.exists():
        print(f"Error: Input file '{input_path}' not found", file=sys.stderr)
        sys.exit(1)
    
    try:
        # Read TRIM file
        with open(input_path, 'r', encoding='utf-8') as f:
            trim_content = f.read()
        
        # Convert to JSON
        json_content = trim.trim_to_json(trim_content)
        
        # Write JSON file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(json_content)
        
        print(f"✓ Converted {input_path} → {output_path}")
        
        # Display metrics
        display_metrics(input_path, output_path)
        
    except Exception as e:
        print(f"Error converting TRIM to JSON: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description='TRIM Format CLI - Convert between JSON and TRIM formats',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s json-to-trim input.json output.trim
  %(prog)s trim-to-json input.trim output.json
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    subparsers.required = True
    
    # json-to-trim command
    json_to_trim_parser = subparsers.add_parser(
        'json-to-trim',
        help='Convert JSON file to TRIM format'
    )
    json_to_trim_parser.add_argument('input', help='Input JSON file')
    json_to_trim_parser.add_argument('output', help='Output TRIM file')
    json_to_trim_parser.set_defaults(func=json_to_trim_cmd)
    
    # trim-to-json command
    trim_to_json_parser = subparsers.add_parser(
        'trim-to-json',
        help='Convert TRIM file to JSON format'
    )
    trim_to_json_parser.add_argument('input', help='Input TRIM file')
    trim_to_json_parser.add_argument('output', help='Output JSON file')
    trim_to_json_parser.set_defaults(func=trim_to_json_cmd)
    
    args = parser.parse_args()
    args.func(args)


if __name__ == '__main__':
    main()
EOF

# Make the CLI tool executable
chmod +x trim-cli

# Create a README for the project
print_info "Creating project README..."
cat > README.md << EOF
# TRIM Format Project

This project has been bootstrapped with the TRIM Format CLI tools.

## CLI Tool Usage

The \`trim-cli\` tool provides commands to convert between JSON and TRIM formats:

### Convert JSON to TRIM
\`\`\`bash
./trim-cli json-to-trim input.json output.trim
\`\`\`

### Convert TRIM to JSON
\`\`\`bash
./trim-cli trim-to-json input.trim output.json
\`\`\`

## Python API

You can also use the trim-format package directly in Python:

\`\`\`python
import trim_format as trim

# Convert JSON string to TRIM
json_str = '{"name": "John", "age": 30}'
trim_str = trim.json_to_trim(json_str)

# Convert TRIM string to JSON
json_str = trim.trim_to_json(trim_str)

# Work with files
trim.json_file_to_trim_file('input.json', 'output.trim')
trim.trim_file_to_json_file('input.trim', 'output.json')
\`\`\`

## Virtual Environment

To activate the virtual environment:
\`\`\`bash
source .venv/bin/activate
\`\`\`

To deactivate:
\`\`\`bash
deactivate
\`\`\`

## Package Information

- Package: trim-format v0.8.0
- Documentation: See the main TRIM Format repository
EOF

# Create a sample JSON file for testing
print_info "Creating sample files..."
cat > sample.json << 'EOF'
{
  "name": "TRIM Format",
  "version": "0.8.0",
  "features": [
    "Token efficient",
    "Human readable",
    "LLM optimized"
  ],
  "metadata": {
    "author": "Thanos Angelatos",
    "license": "BSD-3-Clause"
  }
}
EOF

print_info "Testing CLI tool..."
./trim-cli json-to-trim sample.json sample.trim
./trim-cli trim-to-json sample.trim sample-roundtrip.json

print_info ""
print_info "=========================================="
print_info "Bootstrap completed successfully!"
print_info "=========================================="
print_info ""
print_info "Project created in: $(pwd)"
print_info ""
print_info "Next steps:"
print_info "  1. cd $PROJECT_FOLDER"
print_info "  2. source .venv/bin/activate"
print_info "  3. ./trim-cli json-to-trim <input.json> <output.trim>"
print_info "  4. ./trim-cli trim-to-json <input.trim> <output.json>"
print_info ""
print_info "Sample files created:"
print_info "  - sample.json (original)"
print_info "  - sample.trim (converted to TRIM)"
print_info "  - sample-roundtrip.json (converted back to JSON)"
print_info ""