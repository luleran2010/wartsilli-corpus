"""Run the whole pipeline in order. Extra arguments go to render_prose.py.

    python generators/run_all.py                 # everything; unchanged documents are reused, interrupted runs resume
    python generators/run_all.py --only FAT-W-20 # regenerate one document, then refresh eval
    python generators/run_all.py --force         # regenerate every document
    python generators/run_all.py --mock          # pipeline test without an LLM
    python generators/run_all.py --no-clean      # keep corpus files that the current plan no longer produces
"""
import json, subprocess, sys
from pathlib import Path

G = Path(__file__).parent
ROOT = G.parent
args = [x for x in sys.argv[1:] if x != "--no-clean"]
steps = [["gen_truth.py"], ["plan_defects.py"], ["render_tables.py"], ["render_prose.py", *args]]
for step in steps:
    print(f"\n>>> {' '.join(step)}", flush=True)
    if subprocess.run([sys.executable, str(G / step[0]), *step[1:]]).returncode:
        sys.exit(f"Step failed: {step[0]}")

if "--no-clean" not in sys.argv and "--dry-run" not in sys.argv:
    keep = set(json.loads((ROOT / "eval/manifest_tables.json").read_text(encoding="utf-8")))
    keep |= set(json.loads((ROOT / "eval/manifest_prose.json").read_text(encoding="utf-8")))
    stale = [p for p in (ROOT / "corpus").rglob("*") if p.is_file() and str(p.relative_to(ROOT / "corpus")).replace("\\", "/") not in keep]
    for p in stale:
        p.unlink()
        print(f"removed stale file: {p.relative_to(ROOT)}")
    for d in sorted((ROOT / "corpus").rglob("*"), reverse=True):
        if d.is_dir() and not any(d.iterdir()):
            d.rmdir()

print("\n>>> make_eval.py", flush=True)
if subprocess.run([sys.executable, str(G / "make_eval.py")]).returncode:
    sys.exit("Step failed: make_eval.py")
print("\n>>> make_chat_scenarios.py", flush=True)
if subprocess.run([sys.executable, str(G / "make_chat_scenarios.py")]).returncode:
    sys.exit("Step failed: make_chat_scenarios.py")
