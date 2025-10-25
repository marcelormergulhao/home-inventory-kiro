"""Core interfaces for storage layer"""

from abc import ABC, abstractmethod
from typing import List, Optional
from src.models.item import Item


class ItemRepositoryInterface(ABC):
    """Abstract interface for item repository operations"""

    @abstractmethod
    def create(self, item: Item) -> Item:
        """Create a new item in storage

        Args:
            item: Item instance to create

        Returns:
            Item: Created item with assigned ID

        Raises:
            StorageError: If creation fails
        """
        pass

    @abstractmethod
    def list_all(self) -> List[Item]:
        """Retrieve all items from storage

        Returns:
            List[Item]: All items in storage

        Raises:
            StorageError: If retrieval fails
        """
        pass

    @abstractmethod
    def search(self, query: str) -> List[Item]:
        """Search items by name or description

        Args:
            query: Search term to match against name or description

        Returns:
            List[Item]: Items matching the search criteria

        Raises:
            StorageError: If search fails
        """
        pass
