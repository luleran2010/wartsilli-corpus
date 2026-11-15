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
STATIC_CUSTOMERS = {"K1", "K2"}        # customers with hand-written email threads (P05, P12)


def main():
    cfg = yaml.safe_load((ROOT / "config/defects.yaml").read_text(encoding="utf-8"))
    rng = random.Random(cfg["seed"])
    T = lambda n: yaml.safe_load((ROOT / f"truth/{n}.yaml").read_text(encoding="utf-8"))
    sup, prod, ves, cust = T("suppliers"), T("products"), T("vessels"), T("customers")
    asm = T("assumptions")["versions"]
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
        plan.append({"type": "conflicting_value", "rule": "conflicting_questionnaire", "target": s["id"],
                     "path": f"procurement/questionnaires/{s['id']}_carbon_questionnaire.xlsx",
                     "field": f"suppliers.{s['id']}.pcf.value", "true_value": s["pcf"]["value"],
                     "document_value": round(s["pcf"]["value"] * rng.uniform(*c["factor_range"]), 2),
                     "authoritative_source": f"procurement/EPD_summary_{s['id']}.md"})
    for s in take(cfg["unit_mismatch_questionnaire"]["count"]):
        plan.append({"type": "unit_mismatch", "rule": "unit_mismatch_questionnaire", "target": s["id"],
                     "path": f"procurement/questionnaires/{s['id']}_carbon_questionnaire.xlsx",
                     "field": f"suppliers.{s['id']}.pcf.value", "true_value": s["pcf"]["value"],
                     "document_value": round(s["pcf"]["value"] * 1000), "document_unit": s["pcf"]["unit"],
                     "note": "Value is in kgCO2e/t but labelled tCO2e/t (1000x too large).",
                     "authoritative_source": f"procurement/EPD_summary_{s['id']}.md"})
    c = cfg["superseded_epd"]
    for s in take(c["count"]):
        plan.append({"type": "outdated_version", "rule": "superseded_epd", "target": s["id"],
                     "path": f"procurement/archive/EPD_summary_{s['id']}_2021.md",
                     "field": f"suppliers.{s['id']}.pcf.value", "true_value": s["pcf"]["value"],
                     "document_value": round(s["pcf"]["value"] * c["old_factor"], 2),
                     "document_valid_until": c["old_valid_until"],
                     "authoritative_source": f"procurement/EPD_summary_{s['id']}.md"})
    c = cfg["conflicting_supplier_email"]
    for s in take(c["count"]):
        plan.append({"type": "conflicting_value", "rule": "conflicting_supplier_email", "target": s["id"],
                     "path": f"procurement/email_{s['id']}_footprint.eml",
                     "field": f"suppliers.{s['id']}.pcf.value", "true_value": s["pcf"]["value"],
                     "document_value": round(s["pcf"]["value"] * rng.uniform(*c["factor_range"]), 2),
                     "authoritative_source": f"procurement/EPD_summary_{s['id']}.md"})

    c = cfg["missing_context_testbed"]
    for p in rng.sample([p for p in prod if p not in c.get("exclude", [])], c["count"]):
        plan.append({"type": "missing_context", "rule": "missing_context_testbed", "target": p,
                     "path": f"rnd/testbed_{p}_FAT.csv", "missing": ["fuel", "test standard"],
                     "authoritative_source": f"rnd/FAT_report_{p}.md"})

    c = cfg["telemetry_gap"]
    tel = [v for v in ves if v["telemetry"] and v["id"] not in c.get("exclude", [])]
    gap_targets = rng.sample(tel, c["count"])
    for v in gap_targets:
        start = rng.randint(2, 12 - c["missing_months"])
        plan.append({"type": "coverage_gap", "rule": "telemetry_gap", "target": v["id"],
                     "path": f"fleet/telemetry/{v['id']}_{v['name'].replace(' ', '_')}_2025.csv",
                     "missing_months": [f"2025-{m:02d}" for m in range(start, start + c["missing_months"])]})

    # customer email threads written from templates (customers without a hand-written thread)
    first_vessel = {cu["id"]: next((v for v in ves if v["customer"] == cu["id"]), None) for cu in cust}
    cands = [cu["id"] for cu in cust if cu["id"] not in STATIC_CUSTOMERS and first_vessel[cu["id"]]]
    used = set()
    changed = [s for s in asm["v2"]["segments"] if asm["v2"]["segments"][s] != asm["v3"]["segments"][s]]
    for _ in range(cfg["outdated_assumption_customer_email"]["count"]):
        k = rng.choice([x for x in cands if x not in used and first_vessel[x]["segment"] in changed])
        used.add(k); v = first_vessel[k]
        a2, a3 = asm["v2"]["segments"][v["segment"]], asm["v3"]["segments"][v["segment"]]
        field = "avg_load_pct" if a2["avg_load_pct"] != a3["avg_load_pct"] else "lifetime_years"
        plan.append({"type": "outdated_version", "rule": "outdated_assumption_customer_email", "target": k,
                     "path": f"sales/email_customer_{k}_{v['product']}.eml",
                     "field": f"assumptions.{v['segment']}.{field}", "document_value": a2[field],
                     "current_value": a3[field], "current_version": "v3"})
    for _ in range(cfg["rejected_claim_customer_email"]["count"]):
        k = rng.choice([x for x in cands if x not in used and first_vessel[x]["product"] == "W-32DF"])
        used.add(k); v = first_vessel[k]
        plan.append({"type": "unsupported_claim", "rule": "rejected_claim_customer_email", "target": k,
                     "path": f"sales/email_customer_{k}_{v['product']}.eml", "claim_id": "C02"})

    c = cfg["service_report_mismatch"]
    sv = [x for x in T("service_visits") if x["vessel"] not in {g["id"] for g in gap_targets}]
    for x in rng.sample(sv, c["count"]):
        v = next(y for y in ves if y["id"] == x["vessel"])
        plan.append({"type": "conflicting_value", "rule": "service_report_mismatch", "target": v["id"],
                     "path": f"fleet/service_reports/{v['id']}_service_report_2025.md",
                     "field": f"vessels.{v['id']}.avg_load_2025_pct", "true_value": x["avg_load_2025_pct"],
                     "document_value": round(x["avg_load_2025_pct"] * rng.uniform(*c["factor_range"]), 1),
                     "authoritative_source": f"fleet/telemetry/{v['id']}_{v['name'].replace(' ', '_')}_2025.csv"})

    (ROOT / "truth/defect_plan.json").write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
    for d in plan:
        print(f"{d['type']:18s} {d['rule']:36s} {d['target']:7s} -> {d['path']}")


if __name__ == "__main__":
    main()
