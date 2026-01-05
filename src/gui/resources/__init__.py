"""
GUI resources package.

Contains icons, styles, and other static resources for the GUI interface.
"""

import os

# Resource directory paths
RESOURCES_DIR = os.path.dirname(__file__)
ICONS_DIR = os.path.join(RESOURCES_DIR, 'icons')
STYLES_DIR = os.path.join(RESOURCES_DIR, 'styles')

# Create directories if they don't exist
os.makedirs(ICONS_DIR, exist_ok=True)
os.makedirs(STYLES_DIR, exist_ok=True)