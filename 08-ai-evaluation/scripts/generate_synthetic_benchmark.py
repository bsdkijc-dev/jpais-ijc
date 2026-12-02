#!/usr/bin/env python3
"""Generate the 40-scenario synthetic benchmark dataset and manifest."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.datasets.synthetic_generator import write_synthetic_benchmark_files

if __name__ == "__main__":
    res = write_synthetic_benchmark_files()
    print(json.dumps(res, indent=2))
