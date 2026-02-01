"""
Configuration loader and utilities.
"""

import os
import yaml
import logging
from typing import Dict, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class ConfigLoader:
    """Load configuration from YAML file"""

    def __init__(self, config_path: Optional[str] = None):
        self.config = {}

        if config_path is None:
            config_path = os.path.join(
                os.path.dirname(__file__),
                "..",
                "config",
                "config.yaml"
            )

        self.config_path = config_path
        self.load()

    def load(self):
        """Load configuration from YAML"""
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r') as f:
                    self.config = yaml.safe_load(f) or {}
                logger.info(f"Configuration loaded from {self.config_path}")
            else:
                logger.warning(f"Config file not found: {self.config_path}")
                self.config = self._get_defaults()

        except Exception as e:
            logger.error(f"Error loading config: {e}")
            self.config = self._get_defaults()

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        keys = key.split('.')
        value = self.config

        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default

        return value if value is not None else default

    @staticmethod
    def _get_defaults() -> Dict[str, Any]:
        """Get default configuration"""
        return {
            "llm": {
                "provider": "openai",
                "model": "gpt-4-turbo",
                "temperature": 0.3
            },
            "analysis": {
                "include_docstrings": True,
                "include_type_hints": True
            },
            "diagram": {
                "format": "flowchart",
                "direction": "TB"
            },
            "output": {
                "directory": "./output"
            }
        }


class Logger:
    """Setup logging for the application"""

    @staticmethod
    def setup(log_level: str = "INFO", log_file: Optional[str] = None) -> logging.Logger:
        """Setup logging configuration"""
        logger = logging.getLogger("aiflowdiagram")
        logger.setLevel(getattr(logging, log_level.upper()))

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(getattr(logging, log_level.upper()))
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        # File handler
        if log_file:
            os.makedirs(os.path.dirname(log_file), exist_ok=True)
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(getattr(logging, log_level.upper()))
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)

        return logger


class FileUtils:
    """File utility functions"""

    @staticmethod
    def get_python_files(directory: str, recursive: bool = True) -> list[str]:
        """Get all Python files in directory"""
        pattern = "**/*.py" if recursive else "*.py"
        return [
            str(f) for f in Path(directory).glob(pattern)
            if "__pycache__" not in str(f)
        ]

    @staticmethod
    def ensure_dir(directory: str) -> str:
        """Ensure directory exists"""
        os.makedirs(directory, exist_ok=True)
        return directory

    @staticmethod
    def read_file(filepath: str, encoding: str = "utf-8") -> str:
        """Read file contents"""
        try:
            with open(filepath, 'r', encoding=encoding) as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error reading {filepath}: {e}")
            raise

    @staticmethod
    def write_file(filepath: str, content: str, encoding: str = "utf-8"):
        """Write content to file"""
        try:
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            with open(filepath, 'w', encoding=encoding) as f:
                f.write(content)
            logger.info(f"Written to {filepath}")
        except Exception as e:
            logger.error(f"Error writing {filepath}: {e}")
            raise
