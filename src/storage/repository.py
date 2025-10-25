"""Repository implementation for item data access"""

import sqlite3
from datetime import datetime
from typing import List, Optional

from .interfaces import ItemRepositoryInterface
from .database import DatabaseManager
from ..models.item import Item
from ..utils.exceptions import StorageError, ValidationError


class ItemRepository(ItemRepositoryInterface):
    """SQLite implementation of item repository"""

    def __init__(self, db_manager: Optional[DatabaseManager] = None):
        """Initialize repository with database manager
        
        Args:
            db_manager: Database manager instance. If None, creates default instance.
        """
        self.db_manager = db_manager or DatabaseManager()

    def create(self, item: Item) -> Item:
        """Create a new item in storage

        Args:
            item: Item instance to create

        Returns:
            Item: Created item with assigned ID

        Raises:
            StorageError: If creation fails
            ValidationError: If item validation fails
        """
        # Validate item before storing
        item.validate()
        
        try:
            with self.db_manager.get_connection() as conn:
                # Prepare timestamps
                now = datetime.now()
                created_at = item.created_at or now
                updated_at = item.updated_at or now
                
                # Insert item
                cursor = conn.execute("""
                    INSERT INTO items (name, description, quantity, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    item.name,
                    item.description,
                    item.quantity,
                    created_at.isoformat(),
                    updated_at.isoformat()
                ))
                
                # Create new item with assigned ID
                item_id = cursor.lastrowid
                created_item = Item(
                    id=item_id,
                    name=item.name,
                    description=item.description,
                    quantity=item.quantity,
                    created_at=created_at,
                    updated_at=updated_at
                )
                
                conn.commit()
                return created_item
                
        except sqlite3.IntegrityError as e:
            raise StorageError(
                "Failed to create item due to data constraint violation",
                operation="create_item",
                details=str(e)
            )
        except sqlite3.Error as e:
            raise StorageError(
                "Failed to create item",
                operation="create_item",
                details=str(e)
            )
        except Exception as e:
            raise StorageError(
                "Unexpected error during item creation",
                operation="create_item",
                details=str(e)
            )

    def list_all(self) -> List[Item]:
        """Retrieve all items from storage

        Returns:
            List[Item]: All items in storage, ordered by creation date

        Raises:
            StorageError: If retrieval fails
        """
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.execute("""
                    SELECT id, name, description, quantity, created_at, updated_at
                    FROM items
                    ORDER BY created_at DESC
                """)
                
                items = []
                for row in cursor.fetchall():
                    item = self._row_to_item(row)
                    items.append(item)
                
                return items
                
        except sqlite3.Error as e:
            raise StorageError(
                "Failed to retrieve items",
                operation="list_all_items",
                details=str(e)
            )
        except Exception as e:
            raise StorageError(
                "Unexpected error during item retrieval",
                operation="list_all_items",
                details=str(e)
            )

    def search(self, query: str) -> List[Item]:
        """Search items by name or description

        Args:
            query: Search term to match against name or description (case-insensitive)

        Returns:
            List[Item]: Items matching the search criteria, ordered by relevance

        Raises:
            StorageError: If search fails
        """
        if not query or not query.strip():
            return []
        
        try:
            with self.db_manager.get_connection() as conn:
                # Use LIKE for case-insensitive search
                search_pattern = f"%{query.strip()}%"
                
                cursor = conn.execute("""
                    SELECT id, name, description, quantity, created_at, updated_at
                    FROM items
                    WHERE name LIKE ? COLLATE NOCASE
                       OR description LIKE ? COLLATE NOCASE
                    ORDER BY 
                        CASE 
                            WHEN name LIKE ? COLLATE NOCASE THEN 1
                            WHEN description LIKE ? COLLATE NOCASE THEN 2
                            ELSE 3
                        END,
                        created_at DESC
                """, (search_pattern, search_pattern, search_pattern, search_pattern))
                
                items = []
                for row in cursor.fetchall():
                    item = self._row_to_item(row)
                    items.append(item)
                
                return items
                
        except sqlite3.Error as e:
            raise StorageError(
                "Failed to search items",
                operation="search_items",
                details=str(e)
            )
        except Exception as e:
            raise StorageError(
                "Unexpected error during item search",
                operation="search_items",
                details=str(e)
            )

    def get_by_id(self, item_id: int) -> Optional[Item]:
        """Retrieve item by ID
        
        Args:
            item_id: ID of the item to retrieve
            
        Returns:
            Item: Item with the specified ID, or None if not found
            
        Raises:
            StorageError: If retrieval fails
        """
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.execute("""
                    SELECT id, name, description, quantity, created_at, updated_at
                    FROM items
                    WHERE id = ?
                """, (item_id,))
                
                row = cursor.fetchone()
                if row:
                    return self._row_to_item(row)
                return None
                
        except sqlite3.Error as e:
            raise StorageError(
                f"Failed to retrieve item with ID {item_id}",
                operation="get_item_by_id",
                details=str(e)
            )
        except Exception as e:
            raise StorageError(
                f"Unexpected error retrieving item with ID {item_id}",
                operation="get_item_by_id",
                details=str(e)
            )

    def count(self) -> int:
        """Get total count of items in storage
        
        Returns:
            int: Total number of items
            
        Raises:
            StorageError: If count operation fails
        """
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.execute("SELECT COUNT(*) FROM items")
                result = cursor.fetchone()
                return result[0]
                
        except sqlite3.Error as e:
            raise StorageError(
                "Failed to count items",
                operation="count_items",
                details=str(e)
            )
        except Exception as e:
            raise StorageError(
                "Unexpected error during item count",
                operation="count_items",
                details=str(e)
            )

    def _row_to_item(self, row: sqlite3.Row) -> Item:
        """Convert database row to Item instance
        
        Args:
            row: SQLite row object
            
        Returns:
            Item: Item instance created from row data
        """
        # Parse timestamps
        created_at = datetime.fromisoformat(row['created_at']) if row['created_at'] else None
        updated_at = datetime.fromisoformat(row['updated_at']) if row['updated_at'] else None
        
        return Item(
            id=row['id'],
            name=row['name'],
            description=row['description'],
            quantity=row['quantity'],
            created_at=created_at,
            updated_at=updated_at
        )