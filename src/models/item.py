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
        """Initialize timestamps if not provided and validate data"""
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = datetime.now()
        
        # Validate the item data
        self.validate()

    def validate(self) -> None:
        """Validate item data constraints

        Raises:
            ValidationError: If validation fails
        """
        from ..utils.exceptions import ValidationError
        
        # Validate name
        if not self.name or not self.name.strip():
            raise ValidationError("Item name is required and cannot be empty")
        
        if len(self.name) > 255:
            raise ValidationError("Item name cannot exceed 255 characters")
        
        # Validate quantity
        if not isinstance(self.quantity, int):
            raise ValidationError("Quantity must be an integer")
        
        if self.quantity < 0:
            raise ValidationError("Quantity must be non-negative")
        
        # Validate description if provided
        if self.description is not None and len(self.description) > 1000:
            raise ValidationError("Description cannot exceed 1000 characters")
    
    def update_timestamp(self) -> None:
        """Update the updated_at timestamp to current time"""
        self.updated_at = datetime.now()
