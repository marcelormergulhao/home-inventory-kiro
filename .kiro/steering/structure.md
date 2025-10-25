# Project Structure

## CLI Application Organization
- Keep CLI logic separate from business logic
- Separate data models from storage implementation
- Use clear separation between input parsing and processing
- Maintain simple, focused modules

## Folder Structure
```
/
├── src/                    # Source code
│   ├── cli/               # CLI interface and argument parsing
│   ├── models/            # Data models (Item, Inventory)
│   ├── storage/           # Data persistence layer
│   └── utils/             # Shared utilities
├── tests/                 # Test files
├── data/                  # Default location for inventory data
├── docs/                  # Documentation and usage examples
└── .kiro/                 # Kiro configuration and steering
    └── steering/          # AI assistant guidance
```

## Core Components
- **CLI Module**: Argument parsing, command routing, user interaction
- **Models**: Item class/struct with name, description, quantity fields
- **Storage**: File I/O, data serialization, persistence management
- **Utils**: Validation, formatting, error handling helpers

## File Naming Conventions
- Use language-appropriate conventions
- Keep CLI entry point simple: `main.py`, `index.js`, `main.go`, `main.rs`
- Use descriptive names: `inventory_storage.py`, `item_model.js`
- Avoid deep nesting - prefer flat structure for small CLI apps

## Data Model
```
Item:
  - name: string (required)
  - description: string (optional)
  - quantity: integer (required, >= 0)
  - created_at: timestamp (auto-generated)
  - updated_at: timestamp (auto-generated)
```

## CLI Interface Design
- Use consistent command structure: `inventory <action> [options]`
- Provide clear help text and usage examples
- Implement proper error messages with suggestions
- Support both positional and named arguments
- Consider future commands: add, list, search, update, delete

## Testing Structure
- Test CLI argument parsing separately from business logic
- Mock file system operations for storage tests
- Include integration tests for complete workflows
- Test error conditions and edge cases
- Validate data model constraints

## Documentation
- README.md with installation and usage instructions
- CLI help text and examples
- Data format documentation
- Error handling and troubleshooting guide