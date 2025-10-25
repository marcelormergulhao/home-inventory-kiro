# Design Document

## Overview

The home inventory CLI application is a Python-based command-line tool that provides a simple interface for managing household items. The application follows a layered architecture with clear separation between CLI interface, business logic, and data persistence layers. Built using Click framework for CLI handling and SQLite for data storage, the application emphasizes simplicity, reliability, and maintainability.

## Architecture

The application follows a three-layer architecture:

```
┌─────────────────────────────────────┐
│           CLI Layer                 │
│  (Click commands, argument parsing) │
├─────────────────────────────────────┤
│         Business Logic Layer        │
│    (Item models, validation)        │
├─────────────────────────────────────┤
│        Data Persistence Layer       │
│      (SQLite storage, queries)      │
└─────────────────────────────────────┘
```

### Key Architectural Principles

- **Separation of Concerns**: CLI logic is separate from business logic and data access
- **Single Responsibility**: Each module has a focused, well-defined purpose
- **Dependency Injection**: Storage layer is abstracted to allow for testing and future extensibility
- **Error Handling**: Comprehensive error handling at each layer with user-friendly messages

## Components and Interfaces

### CLI Module (`src/cli/`)

**Purpose**: Handle command-line interface, argument parsing, and user interaction

**Key Components**:
- `main.py`: Entry point with Click group and command definitions
- `commands.py`: Individual command implementations (add, list, search)
- `validators.py`: Input validation and Click parameter types

**Interface**:
```python
@click.group()
def cli():
    """Home Inventory Management CLI"""
    pass

@cli.command()
@click.argument('name')
@click.option('--description', '-d', help='Item description')
@click.option('--quantity', '-q', type=int, default=1, help='Item quantity')
def add(name: str, description: str, quantity: int):
    """Add a new item to inventory"""
    pass
```

### Models Module (`src/models/`)

**Purpose**: Define data structures and business logic validation

**Key Components**:
- `item.py`: Item data class with validation methods
- `inventory.py`: Inventory management business logic

**Interface**:
```python
@dataclass
class Item:
    name: str
    description: Optional[str]
    quantity: int
    created_at: datetime
    updated_at: datetime
    id: Optional[int] = None
    
    def validate(self) -> None:
        """Validate item data constraints"""
        pass
```

### Storage Module (`src/storage/`)

**Purpose**: Handle data persistence and database operations

**Key Components**:
- `database.py`: SQLite connection and schema management
- `repository.py`: Data access layer with CRUD operations
- `migrations.py`: Database schema initialization and updates

**Interface**:
```python
class ItemRepository:
    def create(self, item: Item) -> Item:
        """Create new item in database"""
        pass
    
    def list_all(self) -> List[Item]:
        """Retrieve all items"""
        pass
    
    def search(self, query: str) -> List[Item]:
        """Search items by name or description"""
        pass
```

### Utils Module (`src/utils/`)

**Purpose**: Shared utilities and helper functions

**Key Components**:
- `formatters.py`: Output formatting for CLI display
- `exceptions.py`: Custom exception classes
- `config.py`: Application configuration management

## Data Models

### Item Model

```sql
CREATE TABLE items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    quantity INTEGER NOT NULL CHECK (quantity >= 0),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_items_name ON items(name);
CREATE INDEX idx_items_description ON items(description);
```

### Data Validation Rules

- **Name**: Required, non-empty string, max 255 characters
- **Description**: Optional string, max 1000 characters
- **Quantity**: Required integer, must be > 0
- **Timestamps**: Automatically managed by the system

## Error Handling

### Error Categories

1. **User Input Errors**: Invalid arguments, missing required fields
2. **Data Validation Errors**: Constraint violations, invalid data types
3. **Storage Errors**: Database connection issues, file permissions
4. **System Errors**: Unexpected exceptions, resource limitations

### Error Handling Strategy

```python
class InventoryError(Exception):
    """Base exception for inventory operations"""
    pass

class ValidationError(InventoryError):
    """Data validation failed"""
    pass

class StorageError(InventoryError):
    """Database operation failed"""
    pass
```

### User-Friendly Error Messages

- Clear, actionable error descriptions
- Suggestions for resolving common issues
- Consistent error message formatting
- Appropriate exit codes for scripting

## Testing Strategy

### Unit Testing

- **Models**: Test data validation, business logic
- **Storage**: Test database operations with in-memory SQLite
- **CLI**: Test command parsing and validation (mock storage layer)
- **Utils**: Test formatting and utility functions

### Integration Testing

- **End-to-End Workflows**: Test complete command execution paths
- **Database Integration**: Test with actual SQLite file operations
- **CLI Integration**: Test actual Click command invocation

### Test Structure

```
tests/
├── unit/
│   ├── test_models.py
│   ├── test_storage.py
│   ├── test_cli.py
│   └── test_utils.py
├── integration/
│   ├── test_workflows.py
│   └── test_database.py
└── fixtures/
    └── sample_data.py
```

### Testing Tools and Coverage

- **pytest**: Primary testing framework
- **pytest-cov**: Code coverage reporting (target: >90%)
- **Click Testing**: Use Click's CliRunner for CLI testing
- **Temporary Databases**: Use pytest fixtures for isolated test databases

## Configuration and Deployment

### Application Configuration

- **Database Path**: Configurable via environment variable or CLI option
- **Default Location**: `~/.local/share/inventory/inventory.db`
- **Logging**: Optional debug logging to file or console

### Installation and Distribution

- **Package Structure**: Standard Python package with setup.py/pyproject.toml
- **Entry Point**: Console script for easy command access
- **Dependencies**: Minimal external dependencies (Click, SQLite built-in)

### Development Setup

```bash
# Virtual environment setup
python -m venv venv
source venv/bin/activate

# Development installation
pip install -e .
pip install -r requirements-dev.txt

# Code quality tools
black src/ tests/
flake8 src/ tests/
mypy src/
```