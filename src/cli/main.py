"""Main CLI entry point for home inventory application"""

import click
from typing import Optional

from ..storage.repository import ItemRepository
from ..storage.database import DatabaseManager
from ..utils.exceptions import InventoryError, ValidationError, StorageError, CommandError
from ..utils.config import get_database_path, get_config
from ..utils.formatters import (
    TableFormatter, 
    format_success_message, 
    format_count_message,
    format_empty_inventory_message,
    format_no_search_results_message,
    format_error_message,
    format_help_suggestion
)


@click.group(invoke_without_command=True)
@click.version_option(version="0.1.0", prog_name="Home Inventory CLI")
@click.option(
    '--db-path',
    type=click.Path(),
    help='Path to the inventory database file'
)
@click.option(
    '--config-check',
    is_flag=True,
    help='Validate configuration and exit'
)
@click.pass_context
def cli(ctx: click.Context, db_path: Optional[str], config_check: bool):
    """Home Inventory Management CLI

    A simple command-line tool for managing household inventory items.
    
    \b
    Examples:
        inventory add "Laptop" --description "Dell XPS 13" --quantity 1
        inventory list
        inventory search "laptop"
    
    \b
    Configuration:
        The application uses environment variables for configuration:
        - INVENTORY_DB_PATH: Custom database file path
        - INVENTORY_DATA_DIR: Custom data directory
        - INVENTORY_LOG_LEVEL: Logging level (DEBUG, INFO, WARNING, ERROR)
        - INVENTORY_MAX_RESULTS: Maximum search results (default: 100)
    
    \b
    The inventory data is stored in a SQLite database. By default, the database
    is created at ~/.local/share/inventory/inventory.db, but you can specify
    a custom path using the --db-path option or INVENTORY_DB_PATH environment variable.
    """
    # Ensure context object exists
    ctx.ensure_object(dict)
    
    # Get configuration instance
    config = get_config()
    
    # Handle configuration check (before command processing)
    if config_check:
        if config.validate_configuration():
            click.echo("✓ Configuration is valid")
            click.echo(f"Database path: {config.database_path}")
            click.echo(f"Log level: {config.log_level}")
            click.echo(f"Max search results: {config.max_search_results}")
        else:
            click.echo("✗ Configuration validation failed", err=True)
        ctx.exit(0 if config.validate_configuration() else 1)
    
    # If no command is provided and no config check, show help
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())
        ctx.exit(0)
    
    # Initialize database path
    if db_path:
        from pathlib import Path
        config.set_database_path(Path(db_path))
        ctx.obj['db_path'] = db_path
    else:
        ctx.obj['db_path'] = str(config.database_path)
    
    # Store config in context for commands to use
    ctx.obj['config'] = config
    
    # Initialize repository
    try:
        db_manager = DatabaseManager(ctx.obj['db_path'])
        ctx.obj['repository'] = ItemRepository(db_manager)
    except Exception as e:
        # Create a storage error for better error handling
        storage_error = StorageError(
            "Failed to initialize database",
            operation="initialize",
            details=str(e),
            db_path=ctx.obj['db_path']
        )
        error_msg = format_error_message(storage_error, show_details=True)
        click.echo(error_msg, err=True)
        ctx.exit(1)


def handle_inventory_error(error: Exception, command: str = None) -> None:
    """Handle inventory-related errors with user-friendly messages"""
    # Format the error message
    error_msg = format_error_message(error, show_details=True)
    click.echo(error_msg, err=True)
    
    # Add command-specific help suggestion for certain errors
    if isinstance(error, (ValidationError, InventoryError)):
        help_msg = format_help_suggestion(command)
        click.echo(f"\n{help_msg}", err=True)


@cli.command()
@click.argument('name')
@click.option(
    '--description', '-d',
    help='Description of the item'
)
@click.option(
    '--quantity', '-q',
    type=click.IntRange(min=0),
    default=1,
    help='Quantity of the item (default: 1)'
)
@click.pass_context
def add(ctx: click.Context, name: str, description: Optional[str], quantity: int):
    """Add a new item to the inventory.
    
    NAME is the name of the item to add (required).
    
    \b
    Examples:
        inventory add "Laptop"
        inventory add "Books" --description "Programming books" --quantity 5
        inventory add "Phone" -d "iPhone 13" -q 1
    """
    try:
        # Validate input parameters
        if not name or not name.strip():
            raise ValidationError(
                "Item name cannot be empty",
                field="name",
                value=name,
                suggestion="Please provide a descriptive name for the item"
            )
        
        if len(name.strip()) > 255:
            raise ValidationError(
                "Item name is too long",
                field="name", 
                value=name,
                suggestion="Please use a shorter name (maximum 255 characters)"
            )
        
        if description and len(description.strip()) > 1000:
            raise ValidationError(
                "Item description is too long",
                field="description",
                value=description,
                suggestion="Please use a shorter description (maximum 1000 characters)"
            )
        
        # Import Item here to avoid circular imports
        from ..models.item import Item
        
        # Create new item
        item = Item(
            name=name.strip(),
            description=description.strip() if description else None,
            quantity=quantity
        )
        
        # Get repository from context
        repository = ctx.obj['repository']
        
        # Save item
        created_item = repository.create(item)
        
        # Success message using formatter
        success_msg = format_success_message("Added", created_item)
        click.echo(success_msg)
        
    except Exception as e:
        handle_inventory_error(e, "add")
        ctx.exit(1)


@cli.command()
@click.pass_context
def list(ctx: click.Context):
    """List all items in the inventory.
    
    Displays all inventory items with their details including name, description,
    quantity, and timestamps. Items are ordered by creation date (newest first).
    
    \b
    Example:
        inventory list
    """
    try:
        # Get repository from context
        repository = ctx.obj['repository']
        
        # Retrieve all items
        items = repository.list_all()
        
        if not items:
            click.echo(format_empty_inventory_message())
            return
        
        # Display items using table formatter
        formatter = TableFormatter()
        count_msg = format_count_message(len(items), "item")
        title = f"{count_msg}\n"
        
        formatted_output = formatter.format_items(items, title)
        click.echo(formatted_output)
        
    except Exception as e:
        handle_inventory_error(e, "list")
        ctx.exit(1)


@cli.command()
@click.argument('query')
@click.pass_context
def search(ctx: click.Context, query: str):
    """Search for items in the inventory.
    
    QUERY is the search term to look for in item names and descriptions.
    The search is case-insensitive and matches partial text.
    
    \b
    Examples:
        inventory search "laptop"
        inventory search "book"
        inventory search "phone"
    """
    try:
        # Validate search query
        if not query or not query.strip():
            raise ValidationError(
                "Search query cannot be empty",
                field="query",
                value=query,
                suggestion="Please provide a search term to look for items"
            )
        
        if len(query.strip()) > 100:
            raise ValidationError(
                "Search query is too long",
                field="query",
                value=query,
                suggestion="Please use a shorter search term (maximum 100 characters)"
            )
        
        # Get repository from context
        repository = ctx.obj['repository']
        
        # Perform search
        items = repository.search(query.strip())
        
        if not items:
            click.echo(format_no_search_results_message(query))
            return
        
        # Display search results using table formatter
        formatter = TableFormatter()
        count_msg = format_count_message(len(items), "item")
        title = f"{count_msg} matching '{query}':\n"
        
        formatted_output = formatter.format_items(items, title)
        click.echo(formatted_output)
        
    except Exception as e:
        handle_inventory_error(e, "search")
        ctx.exit(1)


if __name__ == "__main__":
    cli()
