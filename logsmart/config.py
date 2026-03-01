"""Configuration management for LogSmart"""

import json
import os
from pathlib import Path
from typing import Dict, Optional


class Config:
    """Manage LogSmart configuration"""
    
    def __init__(self):
        self.config_dir = Path.home() / ".logsmart"
        self.config_file = self.config_dir / "config.json"
        self._config = self._load_config()
    
    def _load_config(self) -> Dict:
        """Load configuration from file or create default"""
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                return json.load(f)
        return self._default_config()
    
    def _default_config(self) -> Dict:
        """Return default configuration"""
        return {
            "provider": "openai",
            "model": "gpt-4",
            "max_tokens": 1000,
            "temperature": 0.7,
            "default_format": "auto",
            "anomaly_sensitivity": "medium",
            "max_file_size_mb": 100,
            "time_zone": "UTC"
        }
    
    def save(self):
        """Save configuration to file"""
        self.config_dir.mkdir(parents=True, exist_ok=True)
        with open(self.config_file, 'w') as f:
            json.dump(self._config, f, indent=2)
    
    def get(self, key: str, default=None):
        """Get configuration value"""
        return self._config.get(key, default)
    
    def set(self, key: str, value):
        """Set configuration value"""
        self._config[key] = value
        self.save()
    
    def get_api_key(self, provider: Optional[str] = None) -> Optional[str]:
        """Get API key for provider"""
        provider = provider or self.get("provider")
        
        env_vars = {
            "openai": "OPENAI_API_KEY",
            "anthropic": "ANTHROPIC_API_KEY"
        }
        
        if provider in env_vars:
            api_key = os.getenv(env_vars[provider])
            if api_key:
                return api_key
        
        return self._config.get(f"{provider}_api_key")
    
    def set_api_key(self, provider: str, api_key: str):
        """Set API key for provider"""
        self._config[f"{provider}_api_key"] = api_key
        self.save()


# Global config instance
config = Config()