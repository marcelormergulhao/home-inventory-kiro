"""Item data model for inventory management"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Item:
    """Represents an inventory item with validation"""

    name: str
    quantity: int
    description: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    id: Optional[int] = None

    def __post_init__(self):
        """Initialize timestamps if not provided"""
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = datetime.now()

    def validate(self) -> None:
        """Validate item data constraints

        Raises:
            ValidationError: If validation fails
        """
        # This will be implemented in task 2.1
        pass
