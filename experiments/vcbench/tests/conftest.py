import sys
from pathlib import Path

# Make experiments/vcbench importable as top-level modules (``import load``).
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
