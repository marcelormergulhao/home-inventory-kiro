"""Configuration management for the inventory application"""

import os
from pathlib import Path
from typing import Optional


class Config:
    """Application configuration management"""

    def __init__(self):
        self._database_path: Optional[Path] = None

    @property
    def database_path(self) -> Path:
        """Get the database file path

        Returns:
            Path: Path to the SQLite database file
        """
        if self._database_path is None:
            # Check environment variable first
            env_path = os.getenv("INVENTORY_DB_PATH")
            if env_path:
                self._database_path = Path(env_path)
            else:
                # Use default location
                data_dir = Path.home() / ".local" / "share" / "inventory"
                data_dir.mkdir(parents=True, exist_ok=True)
                self._database_path = data_dir / "inventory.db"

        return self._database_path

    def set_database_path(self, path: Path) -> None:
        """Set custom database path

        Args:
            path: Custom path for the database file
        """
        self._database_path = path


# Global configuration instance
config = Config()


def get_database_path() -> str:
    """Get the default database path as a string
    
    Returns:
        str: Path to the database file
    """
    return str(config.database_path)
