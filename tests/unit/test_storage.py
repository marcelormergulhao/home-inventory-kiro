"""Unit tests for storage layer operations"""

import pytest
import tempfile
import sqlite3
from pathlib import Path
from datetime import datetime

from src.storage.database import DatabaseManager
from src.storage.repository import ItemRepository
from src.models.item import Item
from src.utils.exceptions import StorageError, ValidationError


class TestDatabaseManager:
    """Test database connection and schema management"""

    def test_database_initialization_with_custom_path(self):
        """Test database initialization with custom path"""
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "test.db"
            db_manager = DatabaseManager(str(db_path))
            
            assert db_path.exists()
            assert db_manager.db_path == db_path

    def test_database_initialization_creates_schema(self):
        """Test that database initialization creates required schema"""
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "test.db"
            db_manager = DatabaseManager(str(db_path))
            
            with db_manager.get_connection() as conn:
                # Check that items table exists
                cursor = conn.execute("""
                    SELECT name FROM sqlite_master 
                    WHERE type='table' AND name='items'
                """)
                assert cursor.fetchone() is not None
                
                # Check that indexes exist
                cursor = conn.execute("""
                    SELECT name FROM sqlite_master 
                    WHERE type='index' AND name='idx_items_name'
                """)
                assert cursor.fetchone() is not None

    def test_get_connection_context_manager(self):
        """Test database connection context manager"""
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "test.db"
            db_manager = DatabaseManager(str(db_path))
            
            with db_manager.get_connection() as conn:
                assert isinstance(conn, sqlite3.Connection)
                # Test that we can execute queries
                cursor = conn.execute("SELECT 1")
                assert cursor.fetchone()[0] == 1

    def test_database_integrity_check(self):
        """Test database integrity check"""
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "test.db"
            db_manager = DatabaseManager(str(db_path))
            
            assert db_manager.check_database_integrity() is True

    def test_get_database_info(self):
        """Test database information retrieval"""
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "test.db"
            db_manager = DatabaseManager(str(db_path))
            
            info = db_manager.get_database_info()
            
            assert info["path"] == str(db_path)
            assert info["exists"] is True
            assert info["size_bytes"] > 0
            assert info["table_count"] >= 1
            assert info["items_count"] == 0


class TestItemRepository:
    """Test item repository operations"""

    @pytest.fixture
    def repository(self):
        """Create repository with in-memory database for testing"""
        db_manager = DatabaseManager(":memory:")
        return ItemRepository(db_manager)

    @pytest.fixture
    def sample_item(self):
        """Create sample item for testing"""
        return Item(
            name="Test Item",
            description="Test description",
            quantity=5
        )

    def test_create_item_success(self, repository, sample_item):
        """Test successful item creation"""
        created_item = repository.create(sample_item)
        
        assert created_item.id is not None
        assert created_item.name == sample_item.name
        assert created_item.description == sample_item.description
        assert created_item.quantity == sample_item.quantity
        assert created_item.created_at is not None
        assert created_item.updated_at is not None

    def test_create_item_with_invalid_data(self, repository):
        """Test item creation with invalid data"""
        # Test with empty name - should raise ValidationError during Item creation
        with pytest.raises(ValidationError):
            Item(name="", quantity=1)
        
        # Test with negative quantity - should raise ValidationError during Item creation
        with pytest.raises(ValidationError):
            Item(name="Valid Name", quantity=-1)

    def test_list_all_empty_repository(self, repository):
        """Test listing items from empty repository"""
        items = repository.list_all()
        assert items == []

    def test_list_all_with_items(self, repository):
        """Test listing items with data in repository"""
        # Create test items
        item1 = Item(name="Item 1", quantity=1)
        item2 = Item(name="Item 2", quantity=2)
        
        repository.create(item1)
        repository.create(item2)
        
        items = repository.list_all()
        assert len(items) == 2
        # Items should be ordered by creation date (newest first)
        assert items[0].name == "Item 2"
        assert items[1].name == "Item 1"

    def test_search_empty_query(self, repository):
        """Test search with empty query"""
        items = repository.search("")
        assert items == []
        
        items = repository.search("   ")
        assert items == []

    def test_search_no_results(self, repository, sample_item):
        """Test search with no matching results"""
        repository.create(sample_item)
        
        items = repository.search("nonexistent")
        assert items == []

    def test_search_by_name(self, repository):
        """Test search by item name"""
        item1 = Item(name="Laptop Computer", description="Work laptop", quantity=1)
        item2 = Item(name="Desktop Computer", description="Gaming setup", quantity=1)
        item3 = Item(name="Phone", description="Mobile device", quantity=1)
        
        repository.create(item1)
        repository.create(item2)
        repository.create(item3)
        
        # Search for "computer" should match both laptop and desktop
        items = repository.search("computer")
        assert len(items) == 2
        names = [item.name for item in items]
        assert "Laptop Computer" in names
        assert "Desktop Computer" in names

    def test_search_by_description(self, repository):
        """Test search by item description"""
        item1 = Item(name="Laptop", description="Work computer", quantity=1)
        item2 = Item(name="Phone", description="Mobile device", quantity=1)
        
        repository.create(item1)
        repository.create(item2)
        
        items = repository.search("mobile")
        assert len(items) == 1
        assert items[0].name == "Phone"

    def test_search_case_insensitive(self, repository):
        """Test case-insensitive search"""
        item = Item(name="Laptop Computer", description="Work device", quantity=1)
        repository.create(item)
        
        # Test different cases
        for query in ["laptop", "LAPTOP", "Laptop", "COMPUTER", "computer"]:
            items = repository.search(query)
            assert len(items) == 1
            assert items[0].name == "Laptop Computer"

    def test_get_by_id_existing(self, repository, sample_item):
        """Test retrieving existing item by ID"""
        created_item = repository.create(sample_item)
        
        retrieved_item = repository.get_by_id(created_item.id)
        assert retrieved_item is not None
        assert retrieved_item.id == created_item.id
        assert retrieved_item.name == created_item.name

    def test_get_by_id_nonexistent(self, repository):
        """Test retrieving non-existent item by ID"""
        item = repository.get_by_id(999)
        assert item is None

    def test_count_empty_repository(self, repository):
        """Test count on empty repository"""
        count = repository.count()
        assert count == 0

    def test_count_with_items(self, repository):
        """Test count with items in repository"""
        item1 = Item(name="Item 1", quantity=1)
        item2 = Item(name="Item 2", quantity=2)
        
        repository.create(item1)
        assert repository.count() == 1
        
        repository.create(item2)
        assert repository.count() == 2

    def test_repository_with_custom_database_manager(self):
        """Test repository with custom database manager"""
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "custom.db"
            db_manager = DatabaseManager(str(db_path))
            repository = ItemRepository(db_manager)
            
            # Test that repository works with custom database
            item = Item(name="Test Item", quantity=1)
            created_item = repository.create(item)
            
            assert created_item.id is not None
            assert repository.count() == 1


class TestStorageErrorHandling:
    """Test error handling in storage operations"""

    def test_storage_error_with_corrupted_database(self):
        """Test handling of database corruption"""
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "corrupted.db"
            
            # Create a corrupted database file
            with open(db_path, 'w') as f:
                f.write("This is not a valid SQLite database")
            
            # Attempting to initialize should raise StorageError
            with pytest.raises(StorageError):
                DatabaseManager(str(db_path))

    def test_repository_error_handling(self):
        """Test repository error handling with invalid database"""
        # Create repository with invalid database path
        with tempfile.TemporaryDirectory() as temp_dir:
            # Use a directory path instead of file path to cause error
            invalid_path = temp_dir
            
            with pytest.raises(StorageError):
                DatabaseManager(invalid_path)