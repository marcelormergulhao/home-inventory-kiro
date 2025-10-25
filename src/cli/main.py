"""Main CLI entry point for home inventory application"""

import click
from typing import Optional

from ..storage.repository import ItemRepository
from ..storage.database import DatabaseManager
from ..utils.exceptions import InventoryError, ValidationError, StorageError
from ..utils.config import get_database_path


@click.group()
@click.version_option(version="0.1.0")
@click.option(
    '--db-path',
    type=click.Path(),
    help='Path to the inventory database file'
)
@click.pass_context
def cli(ctx: click.Context, db_path: Optional[str]):
    """Home Inventory Management CLI

    A simple command-line tool for managing household inventory items.
    
    \b
    Examples:
        inventory add "Laptop" --description "Dell XPS 13" --quantity 1
        inventory list
        inventory search "laptop"
    
    \b
    The inventory data is stored in a SQLite database. By default, the database
    is created at ~/.local/share/inventory/inventory.db, but you can specify
    a custom path using the --db-path option.
    """
    # Ensure context object exists
    ctx.ensure_object(dict)
    
    # Initialize database path
    if db_path:
        ctx.obj['db_path'] = db_path
    else:
        ctx.obj['db_path'] = get_database_path()
    
    # Initialize repository
    try:
        db_manager = DatabaseManager(ctx.obj['db_path'])
        ctx.obj['repository'] = ItemRepository(db_manager)
    except Exception as e:
        click.echo(f"Error: Failed to initialize database: {e}", err=True)
        ctx.exit(1)


def handle_inventory_error(error: Exception) -> None:
    """Handle inventory-related errors with user-friendly messages"""
    if isinstance(error, ValidationError):
        click.echo(f"Validation Error: {error.get_user_friendly_message()}", err=True)
    elif isinstance(error, StorageError):
        click.echo(f"Storage Error: {error.get_user_friendly_message()}", err=True)
    elif isinstance(error, InventoryError):
        click.echo(f"Error: {error.get_user_friendly_message()}", err=True)
    else:
        click.echo(f"Unexpected error: {error}", err=True)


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
        
        # Success message
        click.echo(f"✓ Added item: {created_item.name}")
        if created_item.description:
            click.echo(f"  Description: {created_item.description}")
        click.echo(f"  Quantity: {created_item.quantity}")
        click.echo(f"  ID: {created_item.id}")
        
    except Exception as e:
        handle_inventory_error(e)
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
            click.echo("Your inventory is empty.")
            click.echo("Use 'inventory add <name>' to add your first item.")
            return
        
        # Display header
        click.echo(f"Found {len(items)} item(s) in your inventory:\n")
        
        # Display items
        for i, item in enumerate(items, 1):
            click.echo(f"{i}. {item.name}")
            if item.description:
                click.echo(f"   Description: {item.description}")
            click.echo(f"   Quantity: {item.quantity}")
            click.echo(f"   Added: {item.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
            if item.updated_at != item.created_at:
                click.echo(f"   Updated: {item.updated_at.strftime('%Y-%m-%d %H:%M:%S')}")
            click.echo(f"   ID: {item.id}")
            if i < len(items):  # Don't add extra line after last item
                click.echo()
        
    except Exception as e:
        handle_inventory_error(e)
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
        # Get repository from context
        repository = ctx.obj['repository']
        
        # Perform search
        items = repository.search(query)
        
        if not items:
            click.echo(f"No items found matching '{query}'.")
            click.echo("Try a different search term or use 'inventory list' to see all items.")
            return
        
        # Display header
        click.echo(f"Found {len(items)} item(s) matching '{query}':\n")
        
        # Display items (same format as list command)
        for i, item in enumerate(items, 1):
            click.echo(f"{i}. {item.name}")
            if item.description:
                click.echo(f"   Description: {item.description}")
            click.echo(f"   Quantity: {item.quantity}")
            click.echo(f"   Added: {item.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
            if item.updated_at != item.created_at:
                click.echo(f"   Updated: {item.updated_at.strftime('%Y-%m-%d %H:%M:%S')}")
            click.echo(f"   ID: {item.id}")
            if i < len(items):  # Don't add extra line after last item
                click.echo()
        
    except Exception as e:
        handle_inventory_error(e)
        ctx.exit(1)


if __name__ == "__main__":
    cli()
