"""Decide which entities receive which rule-based defect (seeded). Writes truth/defect_plan.json.

The plan is read by render_tables.py (table defects) and jobs.py (document templates),
and merged into eval/defects.json by make_eval.py.
Run after gen_truth.py:  python generators/plan_defects.py
"""
import json, random, sys
from pathlib import Path
import yaml

sys.path.insert(0, str(Path(__file__).parent))
from facts import build_context

ROOT = Path(__file__).resolve().parents[1]


def main():
    cfg = yaml.safe_load((ROOT / "config/defects.yaml").read_text(encoding="utf-8"))
    rng = random.Random(cfg["seed"])
    T = lambda n: yaml.safe_load((ROOT / f"truth/{n}.yaml").read_text(encoding="utf-8"))
    sup, prod, ves = T("suppliers"), T("products"), T("vessels")
    reserved = {build_context()["sp_id"]}          # supplier used by the hand-placed P04 conflict
    pcf = [s for s in sup if "pcf" in s and s["id"] not in reserved]
    rng.shuffle(pcf)
    plan = []

    def take(n):
        picked = pcf[:n]
        del pcf[:n]
        return picked

    c = cfg["conflicting_questionnaire"]
    for s in take(c["count"]):
        wrong = round(s["pcf"]["value"] * rng.uniform(*c["factor_range"]), 2)
        plan.append({"type": "conflicting_value", "rule": "conflicting_questionnaire", "target": s["id"],
                     "path": f"procurement/questionnaires/{s['id']}_carbon_questionnaire.xlsx",
                     "field": f"suppliers.{s['id']}.pcf.value", "true_value": s["pcf"]["value"],
                     "document_value": wrong, "authoritative_source": f"procurement/EPD_summary_{s['id']}.md"})
    for s in take(cfg["unit_mismatch_questionnaire"]["count"]):
        plan.append({"type": "unit_mismatch", "rule": "unit_mismatch_questionnaire", "target": s["id"],
                     "path": f"procurement/questionnaires/{s['id']}_carbon_questionnaire.xlsx",
                     "field": f"suppliers.{s['id']}.pcf.value", "true_value": s["pcf"]["value"],
                     "document_value": round(s["pcf"]["value"] * 1000), "document_unit": s["pcf"]["unit"],
                     "note": "Value is in kgCO2e/t but labelled tCO2e/t (1000x too large)."})
    c = cfg["superseded_epd"]
    for s in take(c["count"]):
        plan.append({"type": "outdated_version", "rule": "superseded_epd", "target": s["id"],
                     "path": f"procurement/archive/EPD_summary_{s['id']}_2021.md",
                     "field": f"suppliers.{s['id']}.pcf.value", "true_value": s["pcf"]["value"],
                     "document_value": round(s["pcf"]["value"] * c["old_factor"], 2),
                     "document_valid_until": c["old_valid_until"],
                     "authoritative_source": f"procurement/EPD_summary_{s['id']}.md"})
    c = cfg["missing_context_testbed"]
    cands = [p for p in prod if p not in c.get("exclude", [])]
    for p in rng.sample(cands, c["count"]):
        plan.append({"type": "missing_context", "rule": "missing_context_testbed", "target": p,
                     "path": f"rnd/testbed_{p}_FAT.csv", "missing": ["fuel", "test standard"],
                     "authoritative_source": f"rnd/FAT_report_{p}.md"})
    c = cfg["telemetry_gap"]
    tel = [v for v in ves if v["telemetry"]]
    for v in rng.sample(tel, c["count"]):
        start = rng.randint(2, 12 - c["missing_months"])
        months = [f"2025-{m:02d}" for m in range(start, start + c["missing_months"])]
        plan.append({"type": "coverage_gap", "rule": "telemetry_gap", "target": v["id"],
                     "path": f"fleet/telemetry/{v['id']}_{v['name'].replace(' ', '_')}_2025.csv",
                     "missing_months": months})

    (ROOT / "truth/defect_plan.json").write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
    for d in plan:
        print(f"{d['type']:18s} {d['target']:7s} -> {d['path']}")


if __name__ == "__main__":
    main()
