"""Render structured documents (CSV/XLSX) from truth, as different departments would,
and apply the table defects from truth/defect_plan.json.
Run:  python generators/render_tables.py
"""
import json
from pathlib import Path
import yaml, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
C = ROOT / "corpus"
T = lambda n: yaml.safe_load((ROOT / f"truth/{n}.yaml").read_text(encoding="utf-8"))
plan = json.loads((ROOT / "truth/defect_plan.json").read_text(encoding="utf-8"))
by_rule = lambda r: {d["target"]: d for d in plan if d["rule"] == r}
written = []


def out(rel):
    p = C / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    written.append(rel)
    return p


# R&D: test-bench exports (engineering style). Missing-context defect drops fuel/standard columns.
missing = by_rule("missing_context_testbed")
for name, p in T("products").items():
    rows = [{"Load_%MCR": k, "SFOC_g/kWh": v, "Fuel": "MGO", "Std": "ISO3046"} for k, v in p["sfoc_g_per_kwh"].items()]
    df = pd.DataFrame(rows)
    if name in missing:
        df = df[["Load_%MCR", "SFOC_g/kWh"]]
    df.to_csv(out(f"rnd/testbed_{name}_FAT.csv"), index=False)

# Procurement: spend extract (finance style: EUR, no emissions info)
sup = T("suppliers")
pd.DataFrame([{"Vendor ID": s["id"], "Vendor": s["name"], "Commodity": s["category"],
               "Spend EUR": s["spend_eur"], "Qty (t)": s.get("mass_t", "")} for s in sup]
             ).to_excel(out("procurement/vendor_spend_FY2025.xlsx"), index=False, sheet_name="FY2025")

# Procurement: supplier carbon questionnaires (supplier-filled template). Responded = all PCF suppliers + 2 without data.
conflict, unit_mm = by_rule("conflicting_questionnaire"), by_rule("unit_mismatch_questionnaire")
no_pcf = [s for s in sup if "pcf" not in s and s["basis"] == "mass"]
no_data = no_pcf[: round(len(no_pcf) * 0.6)]          # most suppliers without data still answered
for s in [x for x in sup if "pcf" in x] + no_data:
    if "pcf" in s:
        value, unit, src = s["pcf"]["value"], s["pcf"]["unit"], "Verified EPD (EN 15804+A2)"
        if s["id"] in conflict:
            value, src = conflict[s["id"]]["document_value"], "Internal calculation 2025"
        if s["id"] in unit_mm:
            value = unit_mm[s["id"]]["document_value"]
    else:
        value, unit, src = "not available", "", "No product footprint calculated yet"
    rows = [("Supplier", s["name"]), ("Supplier ID", s["id"]), ("Product category", s["category"]),
            ("Annual volume to Wartsilli (t)", s.get("mass_t", "")),
            ("Carbon footprint, cradle-to-gate", value), ("Unit", unit), ("Data source", src),
            ("Reporting year", 2025), ("Completed by", "Sustainability / Quality department")]
    pd.DataFrame(rows, columns=["Question", "Answer"]).to_excel(
        out(f"procurement/questionnaires/{s['id']}_carbon_questionnaire.xlsx"), index=False, sheet_name="Questionnaire")

# Fleet services: telemetry exports per vessel. Coverage-gap defect removes months.
gap = by_rule("telemetry_gap")
for v in T("vessels"):
    if not v["telemetry"]:
        continue
    rows = v["monthly"]
    if v["id"] in gap:
        rows = [r for r in rows if r["month"] not in gap[v["id"]]["missing_months"]]
    df = pd.DataFrame(rows).rename(columns={"month": "Month", "running_hours": "RunHrs", "avg_load_pct": "AvgLoad_%",
                                            "fuel_mgo_t": "MGO_t", "fuel_lng_t": "LNG_t"})
    df.insert(0, "Engines", v["engines"]); df.insert(0, "EngineType", v["product"]); df.insert(0, "Vessel", v["name"])
    df.to_csv(out(f"fleet/telemetry/{v['id']}_{v['name'].replace(' ', '_')}_2025.csv"), index=False)

# Sales: order book (sales style: segment names differ from sustainability's)
seg_alias = {"container": "Merchant - Container", "cruise": "Cruise & Ferry", "power_plant": "Energy - Baseload"}
with pd.ExcelWriter(out("sales/deliveries_2025.xlsx")) as xw:
    pd.DataFrame([{"Product": p, "Segment": seg_alias[s], "Units delivered 2025": n}
                  for p, segs in T("units_sold").items() for s, n in segs.items() if n]).to_excel(xw, index=False, sheet_name="FY2025")
    pd.DataFrame([{"Product": p, "Segment": seg_alias[s], **{f"Q{i+1}": q[i] for i in range(4)}}
                  for p, segs in T("units_by_quarter").items() for s, q in segs.items() if sum(q)]).to_excel(xw, index=False, sheet_name="By quarter")

# Facilities: annual energy per site (facilities style: MWh, no emissions)
for f in T("factories"):
    pd.DataFrame([("Site", f["name"]), ("Country", f["country"]), ("Electricity purchased (MWh)", f["electricity_mwh"]),
                  ("of which renewable (%)", round(f["renewable_share"] * 100)), ("Natural gas (MWh)", f["natural_gas_mwh"]),
                  ("Test-bed fuel MGO (t)", f["testbed_fuel_t"]), ("Year", 2025)],
                 columns=["Item", "Value"]).to_excel(out(f"facilities/energy_{f['id']}_{f['name'].replace(' ', '_')}_2025.xlsx"),
                                                     index=False)

# Fleet services: customer voyage reports (shipowner MRV-style export, owner's column names)
for vr in T("voyages"):
    df = pd.DataFrame(vr["voyages"]).rename(columns={"voyage": "Voyage No", "departure": "Departure", "from_port": "Port of departure",
                                                      "to_port": "Port of arrival", "eu_scope": "MRV scope",
                                                      "fuel_mgo_t": "MGO consumed (t)", "fuel_lng_t": "LNG consumed (t)"})
    df.insert(0, "Vessel", vr["name"])
    df.to_csv(out(f"fleet/voyage_reports/{vr['vessel']}_{vr['name'].replace(' ', '_')}_voyages_2025.csv"), index=False)

# Sustainability: claim register
pd.DataFrame(T("claims")).to_excel(out("sustainability/claim_register.xlsx"), index=False)

table_defects = [{**d, "job": "tables"} for d in plan if d["path"] in written]
(ROOT / "eval").mkdir(exist_ok=True)
(ROOT / "eval/defects_tables.json").write_text(json.dumps(table_defects, indent=2, ensure_ascii=False), encoding="utf-8")
(ROOT / "eval/manifest_tables.json").write_text(json.dumps(sorted(written), indent=1), encoding="utf-8")
print(f"{len(written)} table files written, {len(table_defects)} table defects applied")
