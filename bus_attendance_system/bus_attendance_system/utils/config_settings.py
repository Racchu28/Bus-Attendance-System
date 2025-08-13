"""Configuration settings for the bus attendance system."""
import os
import json
import configparser

class Config:
    """Configuration manager for the application."""
    
    def __init__(self, config_file="config.ini"):
        self.config_file = config_file
        self.config = configparser.ConfigParser()
        
        # Set default values
        self.config['database'] = {
            'path': 'bus_attendance.db'
        }
        
        self.config['paths'] = {
            'images': 'assets/images',
            'exports': 'exports'
        }
        
        # Load from file if exists
        if os.path.exists(config_file):
            self.config.read(config_file)
    
    def get(self, section, key):
        """Get a configuration value."""
        return self.config.get(section, key)
    
    def set(self, section, key, value):
        """Set a configuration value."""
        if not self.config.has_section(section):
            self.config.add_section(section)
        self.config.set(section, key, value)
        
        # Save changes to file
        with open(self.config_file, 'w') as f:
            self.config.write(f)
    
    def ensure_directories(self):
        """Ensure that required directories exist."""
        os.makedirs(self.get("paths", "images"), exist_ok=True)
        os.makedirs(self.get("paths", "exports"), exist_ok=True)
        
    def get_absolute_path(self, path_key):
        """
        Get absolute path for a configuration path.

        Args:
            path_key: Key of the path in the 'paths' section

        Returns:
            Absolute path
        """
        return os.path.abspath(self.get("paths", path_key) or "")

    def _deep_update(self, target, source):
        """
        Recursively update a nested dictionary.

        Args:
            target: Target dictionary to update
            source: Source dictionary with values to use
        """
        for key, value in source.items():
            if isinstance(target.get(key), dict) and isinstance(value, dict):
                self._deep_update(target[key], value)
            else:
                target[key] = value
