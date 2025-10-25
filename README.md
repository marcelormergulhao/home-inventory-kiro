# Home Inventory CLI

A command-line interface application for managing home inventory items.

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd home-inventory-cli

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e .

# Install development dependencies
pip install -r requirements-dev.txt
```

## Usage

```bash
# Add an item to inventory
inventory add "Laptop" --description "Dell XPS 13" --quantity 1

# List all items
inventory list

# Search for items
inventory search "laptop"

# Get help
inventory --help
```

## Development

```bash
# Run tests
python -m pytest

# Run tests with coverage
python -m pytest --cov=src

# Format code
black src/ tests/

# Lint code
flake8 src/ tests/

# Type checking
mypy src/
```

## Requirements

- Python 3.8+
- Click 8.0+
- SQLite (built-in with Python)