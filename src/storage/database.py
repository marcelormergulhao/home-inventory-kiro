"""SQLite database connection and schema management"""

import sqlite3
import logging
from pathlib import Path
from typing import Optional
from contextlib import contextmanager

from ..utils.exceptions import StorageError


class DatabaseManager:
    """Manages SQLite database connection and schema operations"""

    def __init__(self, db_path: Optional[str] = None):
        """Initialize database manager
        
        Args:
            db_path: Path to SQLite database file. If None, uses default location.
        """
        if db_path is None:
            # Default to user's local data directory
            home = Path.home()
            data_dir = home / ".local" / "share" / "inventory"
            data_dir.mkdir(parents=True, exist_ok=True)
            self.db_path = data_dir / "inventory.db"
        elif db_path == ":memory:":
            # Special case for in-memory database
            self.db_path = ":memory:"
        else:
            self.db_path = Path(db_path)
            # Ensure parent directory exists
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        self._connection: Optional[sqlite3.Connection] = None
        self._schema_initialized = False
        
        # For in-memory databases, create and maintain a persistent connection
        if self.db_path == ":memory:":
            self._connection = sqlite3.connect(":memory:")
            self._connection.execute("PRAGMA foreign_keys = ON")
            self._connection.row_factory = sqlite3.Row
            self._create_schema(self._connection)
        else:
            # For file-based databases, initialize schema once
            self._initialize_database()

    def _initialize_database(self) -> None:
        """Initialize database schema if it doesn't exist"""
        try:
            with self.get_connection() as conn:
                self._create_schema(conn)
                logging.info(f"Database initialized at {self.db_path}")
        except Exception as e:
            raise StorageError(
                "Failed to initialize database",
                operation="database_initialization",
                details=str(e)
            )

    def _create_schema(self, conn: sqlite3.Connection) -> None:
        """Create database schema with tables and indexes"""
        # Create items table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                quantity INTEGER NOT NULL CHECK (quantity >= 0),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create indexes for better search performance
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_items_name 
            ON items(name)
        """)
        
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_items_description 
            ON items(description)
        """)
        
        # Create trigger to automatically update updated_at timestamp
        conn.execute("""
            CREATE TRIGGER IF NOT EXISTS update_items_timestamp 
            AFTER UPDATE ON items
            FOR EACH ROW
            BEGIN
                UPDATE items SET updated_at = CURRENT_TIMESTAMP 
                WHERE id = NEW.id;
            END
        """)
        
        conn.commit()

    @contextmanager
    def get_connection(self):
        """Get database connection with automatic cleanup
        
        Yields:
            sqlite3.Connection: Database connection
            
        Raises:
            StorageError: If connection fails
        """
        conn = None
        try:
            if self.db_path == ":memory:":
                # Use the persistent in-memory connection
                conn = self._connection
            else:
                conn = sqlite3.connect(str(self.db_path))
                # Enable foreign key constraints
                conn.execute("PRAGMA foreign_keys = ON")
                # Use row factory for easier data access
                conn.row_factory = sqlite3.Row
            yield conn
        except sqlite3.Error as e:
            if conn and self.db_path != ":memory:":
                conn.rollback()
            raise StorageError(
                "Database connection failed",
                operation="database_connection",
                details=str(e)
            )
        finally:
            # Don't close the persistent in-memory connection
            if conn and self.db_path != ":memory:":
                conn.close()

    def execute_query(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        """Execute a query and return cursor
        
        Args:
            query: SQL query to execute
            params: Query parameters
            
        Returns:
            sqlite3.Cursor: Query result cursor
            
        Raises:
            StorageError: If query execution fails
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.execute(query, params)
                conn.commit()
                return cursor
        except sqlite3.Error as e:
            raise StorageError(
                "Query execution failed",
                operation="query_execution",
                details=f"Query: {query}, Error: {str(e)}"
            )

    def check_database_integrity(self) -> bool:
        """Check database integrity
        
        Returns:
            bool: True if database is healthy
            
        Raises:
            StorageError: If integrity check fails
        """
        try:
            with self.get_connection() as conn:
                result = conn.execute("PRAGMA integrity_check").fetchone()
                return result[0] == "ok"
        except Exception as e:
            raise StorageError(
                "Database integrity check failed",
                operation="integrity_check",
                details=str(e)
            )

    def get_database_info(self) -> dict:
        """Get database information and statistics
        
        Returns:
            dict: Database information including path, size, and table count
        """
        try:
            if self.db_path == ":memory:":
                info = {
                    "path": ":memory:",
                    "exists": True,
                    "size_bytes": 0
                }
            else:
                info = {
                    "path": str(self.db_path),
                    "exists": self.db_path.exists(),
                    "size_bytes": self.db_path.stat().st_size if self.db_path.exists() else 0
                }
            
            # Always try to get database statistics if we can connect
            try:
                with self.get_connection() as conn:
                    # Get table count
                    result = conn.execute(
                        "SELECT COUNT(*) FROM sqlite_master WHERE type='table'"
                    ).fetchone()
                    info["table_count"] = result[0]
                    
                    # Get items count
                    result = conn.execute("SELECT COUNT(*) FROM items").fetchone()
                    info["items_count"] = result[0]
            except:
                # If we can't connect, set defaults
                info["table_count"] = 0
                info["items_count"] = 0
            
            return info
        except Exception as e:
            raise StorageError(
                "Failed to get database information",
                operation="database_info",
                details=str(e)
            )