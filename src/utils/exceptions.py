"""Custom exception classes for the inventory application"""


class InventoryError(Exception):
    """Base exception for inventory operations"""

    def __init__(self, message: str, details: str = None, suggestion: str = None):
        self.message = message
        self.details = details
        self.suggestion = suggestion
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
        return str(self)


class ValidationError(InventoryError):
    """Data validation failed"""

    def __init__(self, message: str, field: str = None, value=None, suggestion: str = None):
        self.field = field
        self.value = value
        
        # Create detailed message if field and value are provided
        details = None
        if field and value is not None:
            details = f"Field '{field}' has invalid value: {value}"
        elif field:
            details = f"Field '{field}' is invalid"
        
        super().__init__(message, details, suggestion)


class StorageError(InventoryError):
    """Database operation failed"""

    def __init__(self, message: str, operation: str = None, details: str = None):
        self.operation = operation
        
        # Create detailed message if operation is provided
        formatted_details = details
        if operation:
            op_msg = f"Operation '{operation}' failed"
            formatted_details = f"{op_msg}: {details}" if details else op_msg
        
        suggestion = "Please check file permissions and disk space, or try again later."
        super().__init__(message, formatted_details, suggestion)
