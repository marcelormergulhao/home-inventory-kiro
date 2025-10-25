# Technology Stack

## Application Type
- Command-line interface (CLI) application
- Single-purpose tool for home inventory management
- Focus on simplicity and ease of use

## Tech Stack
- **Language**: Python 3.8+
- **CLI Framework**: Click - elegant command line interfaces
- **Data Storage**: SQLite for simplicity
- **Testing**: pytest for unit and integration tests
- **Code Quality**: black (formatting), flake8 (linting), mypy (type checking)

## Required Dependencies
```python
# Core dependencies
click>=8.0.0          # CLI framework
pathlib              # File path handling (built-in)
datetime             # Timestamps (built-in)

# Development dependencies
pytest>=6.0.0        # Testing framework
black                # Code formatting
flake8               # Linting
mypy                 # Type checking
```

## Click Framework Guidelines
- Use Click decorators for command definition
- Implement proper option and argument validation
- Provide clear help text for all commands
- Use Click's built-in types (IntRange, Choice, etc.)
- Leverage Click's error handling and user feedback

## Data Storage
- Start with SQLite to support SQL queries
- Ensure data persistence between CLI invocations
- Implement proper error handling for file operations

## Common Commands
```bash
# Application usage examples
python inventory.py add "Laptop" --description "Dell XPS 13" --quantity 1
python inventory.py add "Books" --description "Programming books collection" --quantity 25
python inventory.py list
python inventory.py search "laptop"

# Development commands
python -m pytest                    # Run tests
python -m pytest --cov=src         # Run tests with coverage
black src/ tests/                   # Format code
flake8 src/ tests/                  # Lint code
mypy src/                          # Type checking
pip install -e .                    # Install in development mode
```

## Project Setup
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install click pytest black flake8 mypy

# Install project in development mode
pip install -e .
```

## Code Quality Standards
- **Formatting**: Use black with default settings (88 char line length)
- **Linting**: Follow flake8 rules, ignore E203 (conflicts with black)
- **Type Hints**: Use type hints for all functions and methods
- **Docstrings**: Use Google-style docstrings for modules, classes, and functions
- **Error Handling**: Use Click's built-in error handling and custom exceptions
- **Testing**: Maintain >90% test coverage, test CLI commands and business logic separately

## Python Conventions
- Use snake_case for variables and functions
- Use PascalCase for classes
- Use UPPER_CASE for constants
- Follow PEP 8 guidelines
- Use pathlib for file operations
- Prefer f-strings for string formatting