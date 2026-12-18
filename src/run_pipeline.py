"""Stage 6: run the whole pipeline with one command.

Steps (each must succeed before the next one starts):
  1. load_incremental.py  - bring new/changed orders into raw
  2. dbt run              - rebuild silver and gold
  3. dbt test             - check the data is still correct
"""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent      # the project folder
DBT_DIR = ROOT / "dbt_project"

STEPS = [
    ("Load new data into raw", [sys.executable, "src/load_incremental.py"], ROOT),
    ("Build silver and gold (dbt run)",
     [sys.executable, "-m", "dbt.cli.main", "run", "--profiles-dir", "."], DBT_DIR),
    ("Check the data (dbt test)",
     [sys.executable, "-m", "dbt.cli.main", "test", "--profiles-dir", "."], DBT_DIR),
]

start = time.time()
for name, cmd, cwd in STEPS:
    print(f"\n=== {name} ===", flush=True)
    result = subprocess.run(cmd, cwd=cwd)
    if result.returncode != 0:
        print(f"\nFAILED at step: {name}. Pipeline stopped.")
        sys.exit(result.returncode)

print(f"\nPipeline finished OK in {time.time() - start:.1f} seconds.")
