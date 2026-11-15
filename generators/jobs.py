"""Load all prose jobs: hand-written jobs (jobs/prose_jobs.yaml) + expanded templates (jobs/templates.yaml).
Defects from truth/defect_plan.json are attached to the job that writes the same path.
"""
import json
from pathlib import Path
from string import Template
import yaml

from facts import build_entities, n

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


def plan_entities(plan, ent, ctx):
    """Entities whose content depends on the defect plan (planted variants) or on a seeded selection."""
    import random
    by_rule = lambda r: {d["target"]: d for d in plan if d["rule"] == r}
    sup = {s["item_id"]: s for s in ent["suppliers_all"]}
    out = {}

    # superseded EPDs (archived copies with old values)
    out["superseded_epd"] = []
    pcf = {s["item_id"]: s for s in ent["suppliers_pcf"]}
    for d in plan:
        if d["rule"] == "superseded_epd":
            old = d["document_value"]
            a1, a2 = round(old * 0.78, 2), round(old * 0.06, 2)
            out["superseded_epd"].append({**pcf[d["target"]], "item_old_pcf": str(old), "item_old_valid": d["document_valid_until"],
                                          "item_old_a1": str(a1), "item_old_a2": str(a2), "item_old_a3": str(round(old - a1 - a2, 2))})

    # supplier footprint email threads: planted conflicts + a seeded mix of clean threads
    MSG2 = {
        "conflict": "Friendly reply giving the carbon footprint figure from the facts as 'from our latest internal calculation'. Describe sustainability work at the plant in general terms. Do not mention any EPD.",
        "epd": "Reply referring to the supplier's verified EPD: give the footprint figure and validity date from the facts and say the EPD summary is attached.",
        "no_data": "Reply that no product carbon footprint has been calculated yet and one is planned for next year; offer material composition and energy data instead. Give no footprint number.",
        "spend": "Reply that a per-product footprint is not meaningful for these services and offer a company-level emissions report later. Give no footprint number.",
    }
    MSG3 = {
        "conflict": "Thank them, confirm the figure will be used in reporting, copy the sustainability analyst.",
        "epd": "Thank them, confirm the EPD will be filed and used, copy the sustainability analyst.",
        "no_data": "Thank them and explain that a generic emission factor will be used until supplier data exists.",
        "spend": "Thank them and explain that a spend-based factor will be used for now.",
    }
    conflict = by_rule("conflicting_supplier_email")
    used = {d["target"] for d in plan} | {ctx["sp_id"]}
    r = random.Random("supplier_emails")
    clean_pool = [s for s in ent["suppliers_all"] if s["item_id"] not in used]
    picks = (r.sample([s for s in clean_pool if s["item_has_pcf"]], 3)
             + r.sample([s for s in clean_pool if not s["item_has_pcf"] and s["item_basis"] == "mass"], 2)
             + r.sample([s for s in clean_pool if s["item_basis"] == "spend"], 1))
    out["supplier_emails"] = []
    for sid, d in conflict.items():
        out["supplier_emails"].append({**sup[sid], "item_variant": "conflict", "item_value_line": f"Footprint figure in this email: {d['document_value']} {sup[sid]['item_unit']}, cradle-to-gate, 'from our latest internal calculation'.",
                                       "item_must": str(d["document_value"])})
    for s in picks:
        v = "epd" if s["item_has_pcf"] else ("no_data" if s["item_basis"] == "mass" else "spend")
        line = (f"Verified EPD value: {s['item_pcf']} {s['item_unit']} cradle-to-gate, valid until {s['item_valid']}." if v == "epd"
                else "No product carbon footprint available from this supplier yet.")
        out["supplier_emails"].append({**s, "item_variant": v, "item_value_line": line, "item_must": s["item_pcf"] if v == "epd" else ""})
    for e in out["supplier_emails"]:
        e["item_msg2"], e["item_msg3"] = MSG2[e["item_variant"]], MSG3[e["item_variant"]]
        e["item_quantity_line"] = (f"Annual volume to {ctx['company']}: {e['item_mass']} t (spend EUR {e['item_spend']})."
                                   if e["item_basis"] == "mass" else f"Annual spend with {ctx['company']}: EUR {e['item_spend']}.")

    # customer email threads (customers without a hand-written thread), with planted variants
    outdated, rejected = by_rule("outdated_assumption_customer_email"), by_rule("rejected_claim_customer_email")
    T = lambda n: yaml.safe_load((ROOT / f"truth/{n}.yaml").read_text(encoding="utf-8"))
    tot = json.loads((ROOT / "truth/computed_totals.json").read_text(encoding="utf-8"))
    v2 = T("assumptions")["versions"]["v2"]["segments"]
    out["customer_threads"] = []
    for c in ent["customers"]:
        if c["item_id"] in ("K1", "K2"):
            continue
        t = dict(c)
        t["item_load_stated"], t["item_lifetime_stated"], t["item_hours_stated"] = c["item_load"], c["item_lifetime"], c["item_hours"]
        t["item_life_stated"], t["item_annual_stated"] = c["item_life"], c["item_annual"]
        t["item_marketing"] = "none - use only approved claims"
        t["item_basis_note"] = "methodology v3"
        if c["item_id"] in outdated:
            a = v2[c["item_segment"]]
            pe = tot["per_engine"]["v2_baseline"][c["item_product"]][c["item_segment"]]
            t.update({"item_load_stated": str(a["avg_load_pct"]), "item_lifetime_stated": str(a["lifetime_years"]),
                      "item_hours_stated": str(a["hours_per_year"]), "item_life_stated": n(pe["lifetime_tco2e"]),
                      "item_annual_stated": n(pe["annual_tco2e"]), "item_basis_note": "the sales manager's usual figures"})
        if c["item_id"] in rejected:
            t["item_marketing"] = ctx["claim_c02_text"].rstrip(".")
        t["item_must_claim"] = "zero-emission ready" if c["item_id"] in rejected else t["item_sfoc_75"]
        t["item_followup"] = ("Ask about methane slip in gas mode and whether the figures include it." if "LNG" in c["item_fuels"]
                              else "Ask whether the load and running-hour assumptions match how the vessel will actually operate.")
        out["customer_threads"].append(t)

    # service reports, with a planted load mismatch
    mism = by_rule("service_report_mismatch")
    out["service_reports"] = []
    for sv in ent["service_visits"]:
        x = dict(sv)
        if sv["item_id"] in mism:
            x["item_load_stated"] = str(mism[sv["item_id"]]["document_value"])
        out["service_reports"].append(x)
    return out


def load_jobs(ctx):
    plan = json.loads((ROOT / "truth/defect_plan.json").read_text(encoding="utf-8"))
    ent = build_entities()
    ent.update(plan_entities(plan, ent, ctx))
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
