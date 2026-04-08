"""Configuration module for environment variables."""

import os
from typing import Optional
from dotenv import load_dotenv


class ConfigError(Exception):
    """Raised when configuration is invalid."""
    pass


class Config:
    """Configuration management for the application."""
    
    def __init__(self):
        """Initialize configuration from environment variables."""
        # Load .env file if it exists
        load_dotenv()
        
        self.bot_token: str = self._get_env_var("BOT_TOKEN")
        self.groq_api_key: str = self._get_env_var("GROQ_API_KEY")
        
    @staticmethod
    def _get_env_var(var_name: str) -> str:
        """Get environment variable with validation."""
        value = os.getenv(var_name)
        
        if not value or not value.strip():
            raise ConfigError(
                f"Missing environment variable: {var_name}\n"
                f"Please set {var_name} in your .env file or system environment."
            )
        
        return value.strip()
    
    def validate(self) -> bool:
        """Validate all required configuration."""
        try:
            # Try to access all config values
            _ = self.bot_token
            _ = self.groq_api_key
            return True
        except ConfigError as e:
            print(f"Configuration validation failed: {e}")
            return False


def get_config() -> Config:
    """Get or create configuration instance."""
    return Config()
