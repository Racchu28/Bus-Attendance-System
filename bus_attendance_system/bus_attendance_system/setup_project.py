"""
Run this script to create all the required empty __init__.py files
and directory structure for the Bus Attendance System project.
"""

import os

# Directories that need __init__.py files
dirs = [
    "database",
    "utils",
    "ui",
]

# Additional directories to create
additional_dirs = [
    "assets/images",
    "assets/icons",
    "exports",
]

# Create main directories and __init__.py files
for dir_path in dirs:
    # Create directory if it doesn't exist
    os.makedirs(dir_path, exist_ok=True)
    
    # Create __init__.py if it doesn't exist
    init_file = os.path.join(dir_path, "__init__.py")
    if not os.path.exists(init_file):
        with open(init_file, 'w') as f:
            f.write('# This file is intentionally left empty to mark this directory as a Python package.\n')

# Create additional directories
for dir_path in additional_dirs:
    os.makedirs(dir_path, exist_ok=True)

print("Project structure created successfully!")