"""Output formatting utilities for the inventory application"""

from datetime import datetime
from typing import List, Optional
from ..models.item import Item


class TableFormatter:
    """Formats items in a table layout for consistent display"""
    
    def __init__(self, show_id: bool = True, show_timestamps: bool = True):
        """Initialize table formatter
        
        Args:
            show_id: Whether to include item ID in output
            show_timestamps: Whether to include creation/update timestamps
        """
        self.show_id = show_id
        self.show_timestamps = show_timestamps
    
    def format_items(self, items: List[Item], title: Optional[str] = None) -> str:
        """Format a list of items as a table
        
        Args:
            items: List of items to format
            title: Optional title to display above the table
            
        Returns:
            str: Formatted table string
        """
        if not items:
            return "No items to display."
        
        # Calculate column widths
        name_width = max(len("Name"), max(len(item.name) for item in items))
        desc_width = max(len("Description"), max(len(item.description or "") for item in items))
        qty_width = max(len("Qty"), max(len(str(item.quantity)) for item in items))
        
        # Limit description width for readability
        desc_width = min(desc_width, 40)
        
        # Build header
        lines = []
        if title:
            lines.append(title)
            lines.append("")
        
        # Table header
        header_parts = [
            f"{'Name':<{name_width}}",
            f"{'Description':<{desc_width}}",
            f"{'Qty':>{qty_width}}"
        ]
        
        if self.show_timestamps:
            header_parts.append("Created")
        
        if self.show_id:
            header_parts.append("ID")
        
        header = " | ".join(header_parts)
        lines.append(header)
        lines.append("-" * len(header))
        
        # Table rows
        for item in items:
            # Truncate description if too long
            desc = item.description or ""
            if len(desc) > desc_width:
                desc = desc[:desc_width-3] + "..."
            
            row_parts = [
                f"{item.name:<{name_width}}",
                f"{desc:<{desc_width}}",
                f"{item.quantity:>{qty_width}}"
            ]
            
            if self.show_timestamps:
                created_str = self.format_timestamp(item.created_at)
                row_parts.append(created_str)
            
            if self.show_id:
                row_parts.append(str(item.id))
            
            lines.append(" | ".join(row_parts))
        
        return "\n".join(lines)
    
    def format_single_item(self, item: Item, show_details: bool = True) -> str:
        """Format a single item with detailed information
        
        Args:
            item: Item to format
            show_details: Whether to show detailed information
            
        Returns:
            str: Formatted item string
        """
        lines = [f"• {item.name}"]
        
        if show_details:
            if item.description:
                lines.append(f"  Description: {item.description}")
            lines.append(f"  Quantity: {item.quantity}")
            
            if self.show_timestamps:
                lines.append(f"  Created: {self.format_timestamp(item.created_at)}")
                if item.updated_at != item.created_at:
                    lines.append(f"  Updated: {self.format_timestamp(item.updated_at)}")
            
            if self.show_id:
                lines.append(f"  ID: {item.id}")
        
        return "\n".join(lines)
    
    @staticmethod
    def format_timestamp(timestamp: datetime) -> str:
        """Format a timestamp for display
        
        Args:
            timestamp: Datetime to format
            
        Returns:
            str: Formatted timestamp string
        """
        return timestamp.strftime("%Y-%m-%d %H:%M")


class CompactFormatter:
    """Formats items in a compact, single-line format"""
    
    def format_items(self, items: List[Item], title: Optional[str] = None) -> str:
        """Format items in compact format
        
        Args:
            items: List of items to format
            title: Optional title to display
            
        Returns:
            str: Formatted string
        """
        if not items:
            return "No items to display."
        
        lines = []
        if title:
            lines.append(title)
            lines.append("")
        
        for i, item in enumerate(items, 1):
            desc_part = f" - {item.description}" if item.description else ""
            lines.append(f"{i}. {item.name} (qty: {item.quantity}){desc_part}")
        
        return "\n".join(lines)


def format_success_message(action: str, item: Item) -> str:
    """Format a success message for item operations
    
    Args:
        action: The action performed (e.g., "Added", "Updated")
        item: The item that was affected
        
    Returns:
        str: Formatted success message
    """
    lines = [f"✓ {action} item: {item.name}"]
    
    if item.description:
        lines.append(f"  Description: {item.description}")
    lines.append(f"  Quantity: {item.quantity}")
    if item.id:
        lines.append(f"  ID: {item.id}")
    
    return "\n".join(lines)


def format_count_message(count: int, context: str = "item") -> str:
    """Format a count message
    
    Args:
        count: Number of items
        context: Context for the count (e.g., "item", "result")
        
    Returns:
        str: Formatted count message
    """
    if count == 0:
        return f"No {context}s found."
    elif count == 1:
        return f"Found 1 {context}:"
    else:
        return f"Found {count} {context}s:"


def format_empty_inventory_message() -> str:
    """Format message for empty inventory
    
    Returns:
        str: Formatted empty inventory message
    """
    return (
        "Your inventory is empty.\n"
        "Use 'inventory add <name>' to add your first item."
    )


def format_no_search_results_message(query: str) -> str:
    """Format message for no search results
    
    Args:
        query: The search query that returned no results
        
    Returns:
        str: Formatted no results message
    """
    return (
        f"No items found matching '{query}'.\n"
        "Try a different search term or use 'inventory list' to see all items."
    )

def format_error_message(error: Exception, show_details: bool = True) -> str:
    """Format error messages consistently across the application
    
    Args:
        error: The exception to format
        show_details: Whether to show detailed error information
        
    Returns:
        str: Formatted error message
    """
    from .exceptions import InventoryError, ValidationError, StorageError, CommandError
    
    if isinstance(error, InventoryError):
        if show_details:
            return f"❌ {error.get_user_friendly_message()}"
        else:
            return f"❌ {error.get_short_message()}"
    else:
        # Handle unexpected errors
        error_msg = f"Unexpected error: {str(error)}"
        if show_details:
            error_msg += "\n💡 Suggestion: Please report this issue if it persists"
        return f"❌ {error_msg}"


def format_validation_errors(errors: List[str]) -> str:
    """Format multiple validation errors
    
    Args:
        errors: List of validation error messages
        
    Returns:
        str: Formatted validation errors
    """
    if not errors:
        return ""
    
    if len(errors) == 1:
        return f"❌ Validation error: {errors[0]}"
    
    lines = ["❌ Multiple validation errors:"]
    for i, error in enumerate(errors, 1):
        lines.append(f"  {i}. {error}")
    
    return "\n".join(lines)


def format_help_suggestion(command: str = None) -> str:
    """Format help suggestion message
    
    Args:
        command: Specific command to get help for
        
    Returns:
        str: Formatted help suggestion
    """
    if command:
        return f"💡 For help with this command, use: inventory {command} --help"
    else:
        return "💡 For help, use: inventory --help"