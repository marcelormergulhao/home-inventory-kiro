"""Configuration management for the inventory application"""

import os
import sys
from pathlib import Path
from typing import Optional, Dict, Any
import logging


class Config:
    """Application configuration management with environment variable support"""

    # Default configuration values
    DEFAULT_CONFIG = {
        "database_filename": "inventory.db",
        "data_directory": ".local/share/inventory",
        "log_level": "INFO",
        "max_search_results": 100,
        "date_format": "%Y-%m-%d %H:%M:%S",
    }

    # Environment variable mappings
    ENV_MAPPINGS = {
        "INVENTORY_DB_PATH": "database_path",
        "INVENTORY_DATA_DIR": "data_directory", 
        "INVENTORY_LOG_LEVEL": "log_level",
        "INVENTORY_MAX_RESULTS": "max_search_results",
        "INVENTORY_DATE_FORMAT": "date_format",
    }

    def __init__(self):
        self._database_path: Optional[Path] = None
        self._config: Dict[str, Any] = self.DEFAULT_CONFIG.copy()
        self._load_environment_variables()

    def _load_environment_variables(self) -> None:
        """Load configuration from environment variables"""
        for env_var, config_key in self.ENV_MAPPINGS.items():
            env_value = os.getenv(env_var)
            if env_value:
                # Convert string values to appropriate types
                if config_key == "max_search_results":
                    try:
                        self._config[config_key] = int(env_value)
                    except ValueError:
                        logging.warning(f"Invalid value for {env_var}: {env_value}. Using default.")
                else:
                    self._config[config_key] = env_value

    @property
    def database_path(self) -> Path:
        """Get the database file path with proper directory creation

        Returns:
            Path: Path to the SQLite database file
        """
        if self._database_path is None:
            # Check for explicit database path first
            explicit_path = os.getenv("INVENTORY_DB_PATH")
            if explicit_path:
                self._database_path = Path(explicit_path)
                # Ensure parent directory exists
                self._database_path.parent.mkdir(parents=True, exist_ok=True)
            else:
                # Build path from data directory and filename
                data_dir = self._resolve_data_directory()
                self._database_path = data_dir / self._config["database_filename"]

        return self._database_path

    def _resolve_data_directory(self) -> Path:
        """Resolve and create the data directory

        Returns:
            Path: Path to the data directory
        """
        data_dir_config = self._config["data_directory"]
        
        # Handle different data directory formats
        if data_dir_config.startswith("/") or (sys.platform == "win32" and ":" in data_dir_config):
            # Absolute path
            data_dir = Path(data_dir_config)
        else:
            # Relative to home directory
            data_dir = Path.home() / data_dir_config

        # Create directory if it doesn't exist
        try:
            data_dir.mkdir(parents=True, exist_ok=True)
        except PermissionError as e:
            # Fallback to current directory if permission denied
            logging.warning(f"Cannot create data directory {data_dir}: {e}. Using current directory.")
            data_dir = Path.cwd() / "data"
            data_dir.mkdir(parents=True, exist_ok=True)

        return data_dir

    def set_database_path(self, path: Path) -> None:
        """Set custom database path with directory creation

        Args:
            path: Custom path for the database file
        """
        # Ensure parent directory exists
        path.parent.mkdir(parents=True, exist_ok=True)
        self._database_path = path

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key

        Args:
            key: Configuration key
            default: Default value if key not found

        Returns:
            Configuration value or default
        """
        return self._config.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Set configuration value

        Args:
            key: Configuration key
            value: Configuration value
        """
        self._config[key] = value

    @property
    def log_level(self) -> str:
        """Get logging level"""
        return self._config["log_level"]

    @property
    def max_search_results(self) -> int:
        """Get maximum search results limit"""
        return self._config["max_search_results"]

    @property
    def date_format(self) -> str:
        """Get date format string"""
        return self._config["date_format"]

    def validate_configuration(self) -> bool:
        """Validate current configuration

        Returns:
            bool: True if configuration is valid
        """
        try:
            # Test database path accessibility
            db_path = self.database_path
            if not db_path.parent.exists():
                return False
            
            # Test write permissions
            test_file = db_path.parent / ".test_write"
            try:
                test_file.touch()
                test_file.unlink()
            except (PermissionError, OSError):
                return False

            # Validate numeric values
            if not isinstance(self.max_search_results, int) or self.max_search_results <= 0:
                return False

            return True
        except Exception:
            return False


# Global configuration instance
config = Config()


def get_database_path() -> str:
    """Get the database path as a string
    
    Returns:
        str: Path to the database file
    """
    return str(config.database_path)


def get_config() -> Config:
    """Get the global configuration instance
    
    Returns:
        Config: Global configuration instance
    """
    return config
