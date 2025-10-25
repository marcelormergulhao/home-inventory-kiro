"""Custom exception classes for the inventory application"""

from typing import Optional, List


class InventoryError(Exception):
    """Base exception for inventory operations"""

    def __init__(self, message: str, details: str = None, suggestion: str = None, 
                 error_code: str = None):
        self.message = message
        self.details = details
        self.suggestion = suggestion
        self.error_code = error_code
        super().__init__(self.message)

    def __str__(self) -> str:
        result = self.message
        if self.details:
            result += f": {self.details}"
        if self.suggestion:
            result += f"\nSuggestion: {self.suggestion}"
        return result

    def get_user_friendly_message(self) -> str:
        """Get a formatted, user-friendly error message"""
        lines = []
        
        # Add error message
        if self.error_code:
            lines.append(f"[{self.error_code}] {self.message}")
        else:
            lines.append(self.message)
        
        # Add details if available
        if self.details:
            lines.append(f"Details: {self.details}")
        
        # Add suggestion if available
        if self.suggestion:
            lines.append(f"💡 Suggestion: {self.suggestion}")
        
        return "\n".join(lines)

    def get_short_message(self) -> str:
        """Get a concise error message without suggestions"""
        if self.details:
            return f"{self.message}: {self.details}"
        return self.message


class ValidationError(InventoryError):
    """Data validation failed"""

    def __init__(self, message: str, field: str = None, value=None, 
                 suggestion: str = None, validation_errors: List[str] = None):
        self.field = field
        self.value = value
        self.validation_errors = validation_errors or []
        
        # Create detailed message if field and value are provided
        details = None
        if field and value is not None:
            details = f"Field '{field}' has invalid value: {repr(value)}"
        elif field:
            details = f"Field '{field}' is invalid"
        
        # Add validation errors to details
        if self.validation_errors:
            error_list = "; ".join(self.validation_errors)
            if details:
                details += f" ({error_list})"
            else:
                details = error_list
        
        # Provide helpful suggestions based on field type
        if not suggestion:
            suggestion = self._get_field_suggestion(field, value)
        
        super().__init__(message, details, suggestion, "VALIDATION_ERROR")
    
    def _get_field_suggestion(self, field: str, value) -> Optional[str]:
        """Generate helpful suggestions based on field and value"""
        if field == "name":
            if not value or (isinstance(value, str) and not value.strip()):
                return "Item name cannot be empty. Please provide a descriptive name."
            elif isinstance(value, str) and len(value) > 255:
                return "Item name is too long. Please use a shorter name (max 255 characters)."
        elif field == "quantity":
            if value is not None and value < 0:
                return "Quantity must be a non-negative number (0 or greater)."
            elif not isinstance(value, int):
                return "Quantity must be a whole number (integer)."
        elif field == "description" and isinstance(value, str) and len(value) > 1000:
            return "Description is too long. Please use a shorter description (max 1000 characters)."
        
        return None


class StorageError(InventoryError):
    """Database operation failed"""

    def __init__(self, message: str, operation: str = None, details: str = None, 
                 db_path: str = None):
        self.operation = operation
        self.db_path = db_path
        
        # Create detailed message if operation is provided
        formatted_details = details
        if operation:
            op_msg = f"Database operation '{operation}' failed"
            formatted_details = f"{op_msg}: {details}" if details else op_msg
        
        # Generate context-aware suggestions
        suggestion = self._get_storage_suggestion(operation, details, db_path)
        
        super().__init__(message, formatted_details, suggestion, "STORAGE_ERROR")
    
    def _get_storage_suggestion(self, operation: str, details: str, db_path: str) -> str:
        """Generate helpful suggestions based on storage error context"""
        suggestions = []
        
        # Check for common error patterns
        if details and "permission" in details.lower():
            suggestions.append("Check file permissions for the database directory")
            if db_path:
                suggestions.append(f"Ensure you have write access to: {db_path}")
        elif details and ("disk" in details.lower() or "space" in details.lower()):
            suggestions.append("Check available disk space")
        elif details and "lock" in details.lower():
            suggestions.append("Another process may be using the database - try again in a moment")
        elif operation == "create" and details and "exists" in details.lower():
            suggestions.append("Item may already exist - try using a different name")
        elif operation in ["list_all", "search"] and details:
            suggestions.append("Database may be corrupted - try recreating it")
        
        # Add general suggestions
        if not suggestions:
            suggestions.extend([
                "Check file permissions and disk space",
                "Try running the command again",
                "Use --db-path to specify a different database location"
            ])
        
        return "; ".join(suggestions)


class CommandError(InventoryError):
    """Command execution or validation failed"""
    
    def __init__(self, message: str, command: str = None, suggestion: str = None):
        self.command = command
        
        details = f"Command '{command}' failed" if command else None
        
        if not suggestion:
            suggestion = self._get_command_suggestion(command)
        
        super().__init__(message, details, suggestion, "COMMAND_ERROR")
    
    def _get_command_suggestion(self, command: str) -> str:
        """Generate helpful suggestions for command errors"""
        if command == "add":
            return "Use: inventory add <name> --description <desc> --quantity <num>"
        elif command == "search":
            return "Use: inventory search <search-term>"
        elif command == "list":
            return "Use: inventory list (no additional arguments needed)"
        else:
            return "Use 'inventory --help' to see available commands and options"
