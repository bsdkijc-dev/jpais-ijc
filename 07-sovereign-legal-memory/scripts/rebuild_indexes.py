#!/usr/bin/env python3
"""Rebuilds FTS5 and semantic indexes from operational memory."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts.index_memory import main

if __name__ == "__main__":
    main()
