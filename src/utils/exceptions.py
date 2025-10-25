"""Custom exception classes for the inventory application"""


class InventoryError(Exception):
    """Base exception for inventory operations"""

    def __init__(self, message: str, details: str = None):
        self.message = message
        self.details = details
        super().__init__(self.message)

    def __str__(self) -> str:
        if self.details:
            return f"{self.message}: {self.details}"
        return self.message


class ValidationError(InventoryError):
    """Data validation failed"""

    pass


class StorageError(InventoryError):
    """Database operation failed"""

    pass
