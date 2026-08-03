#!/usr/bin/env python3
"""
Media Format Converter - entry point.

Run with: python main.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from gui import main  # noqa: E402

if __name__ == "__main__":
    main()
