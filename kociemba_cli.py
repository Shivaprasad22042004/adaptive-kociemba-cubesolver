#!/usr/bin/env python3

"""
Entry point script for the Kociemba Cube Solver CLI.

This script provides a convenient way to run the solver from the command line.
"""

import sys
from src.cli import main

if __name__ == '__main__':
    sys.exit(main())