"""Load all prose jobs: hand-written jobs (jobs/prose_jobs.yaml) + expanded templates (jobs/templates.yaml).
Defects from truth/defect_plan.json are attached to the job that writes the same path.
"""
import json
from pathlib import Path
from string import Template
import yaml

from facts import build_entities

ROOT = Path(__file__).resolve().parents[1]


def fill(obj, ctx):
    """Recursively substitute ${var} in strings; fails loudly on unknown variables."""
    if isinstance(obj, str):
        return Template(obj).substitute(ctx)
    if isinstance(obj, list):
        return [fill(x, ctx) for x in obj]
    if isinstance(obj, dict):
        return {fill(k, ctx): fill(v, ctx) for k, v in obj.items()}
    return obj


def plan_entities(plan, ent):
    """Entities that only exist because of a planned defect (e.g. the superseded EPD)."""
    sup = {s["item_id"]: s for s in ent["suppliers_pcf"]}
    out = []
    for d in plan:
        if d["rule"] == "superseded_epd":
            old = d["document_value"]
            a1, a2 = round(old * 0.78, 2), round(old * 0.06, 2)
            out.append({**sup[d["target"]], "item_old_pcf": str(old), "item_old_valid": d["document_valid_until"],
                        "item_old_a1": str(a1), "item_old_a2": str(a2), "item_old_a3": str(round(old - a1 - a2, 2))})
    return {"superseded_epd": out}


def load_jobs(ctx):
    plan = json.loads((ROOT / "truth/defect_plan.json").read_text(encoding="utf-8"))
    ent = build_entities()
    ent.update(plan_entities(plan, ent))
    jobs = fill(yaml.safe_load((ROOT / "jobs/prose_jobs.yaml").read_text(encoding="utf-8")), ctx)
    for t in yaml.safe_load((ROOT / "jobs/templates.yaml").read_text(encoding="utf-8")) or []:
        body = {k: v for k, v in t.items() if k not in ("template", "foreach")}
        for item in ent[t["foreach"]]:
            job = fill(body, {**ctx, **item})
            job["template"] = t["template"]
            jobs.append(job)
    paths = [j["path"] for j in jobs]
    dupes = {p for p in paths if paths.count(p) > 1}
    if dupes:
        raise ValueError(f"Two jobs write the same file: {sorted(dupes)}")
    for j in jobs:
        j.setdefault("defects", [])
        j["defects"] += [{k: v for k, v in d.items() if k != "path"} for d in plan if d["path"] == j["path"]]
    return jobs
