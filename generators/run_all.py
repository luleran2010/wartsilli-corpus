"""Run the whole pipeline in order. Extra arguments go to render_prose.py.

    python generators/run_all.py                 # everything, model from config/generation.yaml
    python generators/run_all.py --only FAT-W-20 # regenerate one document, then refresh eval
    python generators/run_all.py --mock          # pipeline test without an LLM
"""
import subprocess, sys
from pathlib import Path

G = Path(__file__).parent
steps = [["gen_truth.py"], ["plan_defects.py"], ["render_tables.py"], ["render_prose.py", *sys.argv[1:]], ["make_eval.py"]]
for step in steps:
    print(f"\n>>> {' '.join(step)}", flush=True)
    if subprocess.run([sys.executable, str(G / step[0]), *step[1:]]).returncode:
        sys.exit(f"Step failed: {step[0]}")
