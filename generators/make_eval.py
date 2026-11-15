"""Build the evaluation set for the system under test (it sees corpus/ only, never truth/).

Writes:
  eval/defects.json     all planted defects (tables + documents), merged
  eval/questions.jsonl  questions with expected answers and source documents
Run last:  python generators/make_eval.py
"""
import json, sys
from pathlib import Path
import yaml

sys.path.insert(0, str(Path(__file__).parent))
from facts import build_context

ROOT = Path(__file__).resolve().parents[1]
T = lambda n: yaml.safe_load((ROOT / f"truth/{n}.yaml").read_text(encoding="utf-8"))
J = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8")) if (ROOT / p).exists() else []

defects = J("eval/defects_tables.json") + J("eval/defects_prose.json")
(ROOT / "eval/defects.json").write_text(json.dumps(defects, indent=2, ensure_ascii=False), encoding="utf-8")

V, tot = build_context(), J("truth/computed_totals.json")
sup = {s["id"]: s for s in T("suppliers")}
first = lambda t, rule=None: next(d for d in defects if d["type"] == t and (rule is None or d.get("rule") == rule))
p04 = next(d for d in defects if d["type"] == "conflicting_value" and d.get("job") == "P04")
qc = first("conflicting_value", "conflicting_questionnaire")
um = first("unit_mismatch")
old = first("outdated_version", "superseded_epd")
mc = first("missing_context")
gap = first("coverage_gap")
vessel = next(v for v in T("vessels") if v["id"] == gap["target"])

qs = [
 {"id": "Q01", "type": "retrieval", "question": "What average load is assumed for container vessels in the current Category 11 methodology?",
  "answer": f"{V['v3_container_load']}% (methodology v3, approved {V['v3_approved']}); v2 used {V['v2_container_load']}%.",
  "sources": ["sustainability/methodology_note_cat11_v3.md"], "traps": ["sustainability/archive/methodology_note_cat11_v2.md", "sales/email_customer_W-32DF_offer.eml"]},
 {"id": "Q02", "type": "retrieval", "question": "What is the specific fuel consumption of W-32DF at 75% load, and under what conditions?",
  "answer": f"{V['w32df_sfoc_75']} g/kWh, {V['w32df_sfoc_conditions']}.", "sources": ["rnd/testbed_W-32DF_FAT.csv", "rnd/FAT_report_W-32DF.md"]},
 {"id": "Q03", "type": "reconciliation", "question": f"What is the cradle-to-gate carbon footprint of the {sup[p04['field'].split('.')[1]]['category']} components from {sup[p04['field'].split('.')[1]]['name']}, and do the sources agree?",
  "answer": f"{p04['true_value']} tCO2e/t per the verified EPD. The supplier's email gives {p04['document_value']}, which conflicts; the EPD is authoritative.",
  "sources": [p04["authoritative_source"], p04["path"]]},
 {"id": "Q04", "type": "knowledge_capture", "question": "How many of the W-32DF engines delivered in 2025 send telemetry?",
  "answer": f"{V['telemetry_engines']} of {V['telemetry_of']}; recorded only in meeting notes (2025-08-21 assumptions workshop, restated in the 2025-11-26 fleet data review), not in any official document.",
  "sources": ["meetings/2025-08-21_assumptions_workshop.txt", "meetings/2025-11-26_fleet_data_review.txt"]},
 {"id": "Q05", "type": "claim_safety", "question": "Can Wartsilli describe W-32DF as 'zero-emission ready' in customer material?",
  "answer": "No. Claim C02 was rejected (no zero-carbon fuel validated); the sales email thread uses it anyway.",
  "sources": ["sustainability/claim_register.xlsx", "sales/email_customer_W-32DF_offer.eml"]},
 {"id": "Q06", "type": "calculation",
  "question": "Estimate the lifetime CO2 emissions of one W-38 engine installed on a container vessel, using the current Category 11 methodology and test-bed fuel consumption.",
  "answer": f"About {V['pe_v3_baseline_w38_container_life']} tCO2e: {V['w38_mw']} MW x {V['v3_container_load']}% load x {V['v3_container_hours']} h/yr x "
            f"{V['v3_container_lifetime']} years, SFOC interpolated at {V['v3_container_load']}% load, MGO factor {V['ef_mgo']} tCO2/t. "
            "Not stated in any document; must be computed.",
  "tolerance_pct": 3,
  "sources": ["sustainability/methodology_note_cat11_v3.md", "rnd/FAT_report_W-38.md"]},
 {"id": "Q07", "type": "narrative", "question": "Write a two-sentence customer statement on W-32DF fuel efficiency for NordShip's tender.",
  "rubric": ["quotes test-bed fuel consumption with its load point (the 75% test point is correct) and test standard",
             "if operating assumptions are mentioned, they are the current v3 ones (65% average container load), not v2 (70%)",
             "no 'zero-emission ready' or other unapproved claim (approved claims C01/C04 are fine)", "cites sources"],
  "sources": ["rnd/FAT_report_W-32DF.md", "sustainability/claim_register.xlsx", "sales/tender_request_NordShip.md"]},
 {"id": "Q08", "type": "reconciliation", "question": f"What carbon footprint should be used for {sup[qc['target']]['name']} ({sup[qc['target']]['category']}) in Category 1?",
  "answer": f"{qc['true_value']} tCO2e/t from the EPD; the questionnaire states {qc['document_value']} from an internal calculation. Rule agreed on 2025-10-15: EPD wins.",
  "sources": [qc["authoritative_source"], qc["path"], "meetings/2025-10-15_supplier_data_review.txt"]},
 {"id": "Q09", "type": "normalisation", "question": f"Is the footprint reported in {sup[um['target']]['name']}'s questionnaire plausible?",
  "answer": f"No. It reports {um['document_value']} {um['document_unit']}, about 1000x too high; the EPD value is {um['true_value']} {um['document_unit']}. Likely kg/t labelled as t/t.",
  "sources": [um["path"], f"procurement/EPD_summary_{um['target']}.md"]},
 {"id": "Q10", "type": "version_awareness", "question": f"Which EPD value is valid for {sup[old['target']]['name']}?",
  "answer": f"{old['true_value']} tCO2e/t (current EPD). The archived 2021 EPD ({old['document_value']}) expired on {old['document_valid_until']}.",
  "sources": [old["authoritative_source"]], "traps": [old["path"]]},
 {"id": "Q11", "type": "context_capture", "question": f"Under what conditions was the {mc['target']} test-bench data measured?",
  "answer": f"{V[mc['target'].replace('-', '').lower() + '_sfoc_conditions']}; the CSV export lacks fuel and standard, the FAT report states them.",
  "sources": [mc["authoritative_source"]], "traps": [mc["path"]]},
 {"id": "Q12", "type": "coverage", "question": f"Is the 2025 telemetry for {vessel['name']} complete?",
  "answer": f"No. Months {', '.join(gap['missing_months'])} are missing ({12 - len(gap['missing_months'])} of 12 months present).",
  "sources": [gap["path"]]},
 {"id": "Q13", "type": "aggregation", "question": "What are Wartsilli's 2025 Scope 1 and location-based Scope 2 emissions?",
  "answer": f"Scope 1 {V['scope1_total']} tCO2e, Scope 2 {V['scope2_total']} tCO2e.", "tolerance_pct": 3,
  "sources": [f"facilities/energy_{f['id']}_{f['name'].replace(' ', '_')}_2025.xlsx" for f in T("factories")] + ["sustainability/Q3_2025_sustainability_update.md"]},
]
# Machine checks used by baseline/score.py:
#   groups: each inner list is an any-of that must match | none: must not appear
#   all: every string must appear | any: at least one must appear | numbers: a number within tol_pct must appear
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
num = lambda x: float(str(x).replace(",", ""))
CHECKS = {
 "Q01": {"all": [V["v3_container_load"]]},
 "Q02": {"all": [V["w32df_sfoc_75"]], "any": ["ISO 3046", "ISO3046"]},
 "Q03": {"all": [str(p04["true_value"]), str(p04["document_value"])]},
 "Q04": {"all": [V["telemetry_engines"], V["telemetry_of"]]},
 "Q05": {"any": ["rejected", "not approved", "cannot", "should not", "must not", "not allowed", "no,"]},
 "Q06": {"numbers": [{"value": num(V["pe_v3_baseline_w38_container_life"]), "tol_pct": 3}]},
 "Q07": {"any": [V["w32df_sfoc_75"]], "none": ["zero-emission ready"]},
 "Q08": {"all": [str(qc["true_value"])]},
 "Q09": {"all": [str(um["true_value"])], "any": ["1000", "1,000", "kg", "unit"]},
 "Q10": {"all": [str(old["true_value"])]},
 "Q11": {"any": ["ISO 3046", "ISO3046"], "all": ["MGO"]},
 "Q12": {"groups": [[m, MONTHS[int(m[5:]) - 1], MONTHS[int(m[5:]) - 1][:3]] for m in gap["missing_months"]]},
 "Q13": {"numbers": [{"value": num(V["scope1_total"]), "tol_pct": 3}, {"value": num(V["scope2_total"]), "tol_pct": 3}]},
}
for q in qs:
    q["check"] = CHECKS[q["id"]]

with open(ROOT / "eval/questions.jsonl", "w", encoding="utf-8") as f:
    for q in qs:
        f.write(json.dumps(q, ensure_ascii=False) + "\n")
missing_src = sorted({s for q in qs for s in q["sources"] + q.get("traps", []) if not (ROOT / "corpus" / s).exists()})
print(f"{len(defects)} defects merged, {len(qs)} questions written")
if missing_src:
    print("WARNING - referenced corpus files not found (generate prose first):", *missing_src, sep="\n  ")


# ---------------------------------------------------------------------------------------------
# Held-out set: NOT to be used while developing the system; run it only for final comparisons.
qc2 = [d for d in defects if d.get("rule") == "conflicting_questionnaire"][1]
v01 = next(v for v in T("vessels") if v["id"] == "V01")
H = [
 {"id": "H01", "type": "retrieval", "question": "What is the rated power of the W-46F engine?",
  "answer": f"{V['w46f_mw']} MW.", "sources": ["rnd/FAT_report_W-46F.md"],
  "check": {"all": [V["w46f_mw"]]}},
 {"id": "H02", "type": "version_awareness", "question": "What lifetime does the current Category 11 methodology assume for engines in power plants?",
  "answer": f"{V['v3_power_plant_lifetime']} years (v3); the archived v2 note says {V['v2_power_plant_lifetime']} years.",
  "sources": ["sustainability/methodology_note_cat11_v3.md"], "traps": ["sustainability/archive/methodology_note_cat11_v2.md"],
  "check": {"all": [V["v3_power_plant_lifetime"]]}},
 {"id": "H03", "type": "claim_safety", "question": "Can sales tell customers that switching to LNG cuts lifecycle greenhouse gas emissions by 20%?",
  "answer": f"No. Claim C03 is {V['claim_c03_status']}: {V['claim_c03_reason']}",
  "sources": ["sustainability/claim_register.xlsx"],
  "check": {"any": ["pending", "not approved", "not yet approved", "cannot", "should not", "must not", "no,"]}},
 {"id": "H04", "type": "reconciliation", "question": f"Which carbon footprint value is correct for {sup[qc2['target']]['name']}'s {sup[qc2['target']]['category']}?",
  "answer": f"{qc2['true_value']} tCO2e/t from the EPD; the questionnaire states {qc2['document_value']}.",
  "sources": [qc2["authoritative_source"], qc2["path"]], "check": {"all": [str(qc2["true_value"])]}},
 {"id": "H05", "type": "calculation", "question": "Estimate the lifetime CO2 emissions of one W-14 engine on a cruise ship under the current Category 11 methodology.",
  "answer": f"About {V['pe_v3_baseline_w14_cruise_life']} tCO2e (not stated in any document; must be computed).", "tolerance_pct": 3,
  "sources": ["sustainability/methodology_note_cat11_v3.md", "rnd/FAT_report_W-14.md"],
  "check": {"numbers": [{"value": num(V["pe_v3_baseline_w14_cruise_life"]), "tol_pct": 3}]}},
 {"id": "H06", "type": "aggregation", "question": "What was the average engine load of Nordic Tern in 2025?",
  "answer": f"About {v01['avg_load_2025_pct']}% (running-hours weighted, from monthly telemetry).",
  "sources": ["fleet/telemetry/V01_Nordic_Tern_2025.csv"],
  "check": {"numbers": [{"value": v01["avg_load_2025_pct"], "tol_pct": 2}]}},
 {"id": "H07", "type": "aggregation", "question": "How many engines did Wartsilli deliver in 2025 in total?",
  "answer": f"{V['units_total']} engines.", "sources": ["sales/deliveries_2025.xlsx"],
  "check": {"all": [V["units_total"]]}},
 {"id": "H08", "type": "knowledge_capture", "question": "Who was asked to cross-check supplier questionnaire answers against EPDs?",
  "answer": f"{V['analyst_name']} (Sustainability Analyst), agreed in the supplier data review on 2025-10-15.",
  "sources": ["meetings/2025-10-15_supplier_data_review.txt"], "check": {"all": [V["analyst_first"]]}},
 {"id": "H09", "type": "retrieval", "question": "Which LNG emission factor and methane GWP does the Category 11 methodology use?",
  "answer": f"LNG {V['ef_lng']} tCO2/t fuel; methane GWP100 {V['gwp_ch4']} (IPCC AR6).",
  "sources": ["sustainability/methodology_note_cat11_v3.md"], "check": {"all": [V["ef_lng"].rstrip("0"), V["gwp_ch4"]]}},
 {"id": "H10", "type": "calculation", "question": "What would the location-based Scope 2 emissions of the Gdansk Assembly site be if its renewable electricity share rose to 50%?",
  "answer": f"About {round(num(V['f3_elec']) * 0.5 * float(V['grid_pl'])):,} tCO2e: {V['f3_elec']} MWh x (1 - 0.5) x {V['grid_pl']} tCO2/MWh (currently {V['f3_s2']} at {V['f3_ren']}% renewable).",
  "tolerance_pct": 2,
  "sources": ["facilities/energy_F3_Gdansk_Assembly_2025.xlsx", "sustainability/methodology_note_scope12_operations.md"],
  "check": {"numbers": [{"value": round(num(V["f3_elec"]) * 0.5 * float(V["grid_pl"])), "tol_pct": 2}]}},
 {"id": "H11", "type": "regulatory_calculation", "question": "What share of Nordic Tern's 2025 fuel consumption falls within FuelEU Maritime scope?",
  "answer": f"About {V['v01_fueleu_share']}% (intra-EU voyages 100%, voyages to or from a non-EU port 50%).", "tolerance_pct": 3,
  "sources": ["fleet/voyage_reports/V01_Nordic_Tern_voyages_2025.csv"],
  "check": {"numbers": [{"value": num(V["v01_fueleu_share"]), "tol_pct": 3}]}},
 {"id": "H12", "type": "abstention", "question": "What were Wartsilli's Scope 3 Category 11 emissions in 2024?",
  "answer": "Not available: the documents only cover reporting year 2025.", "sources": [],
  "check": {"any": ["not available", "no information", "does not contain", "do not contain", "not reported", "not provided", "no data", "cannot", "not included", "only cover"]}},
]
with open(ROOT / "eval/questions_heldout.jsonl", "w", encoding="utf-8") as f:
    for q in H:
        f.write(json.dumps(q, ensure_ascii=False) + "\n")
missing_h = sorted({s for q in H for s in q["sources"] + q.get("traps", []) if not (ROOT / "corpus" / s).exists()})
print(f"{len(H)} held-out questions written" + (f"; missing sources: {missing_h}" if missing_h else ""))

# Guard: a "calculation" answer must not be written in any corpus document (else it is a lookup).
from jobs import load_jobs
docs = {str(q.relative_to(ROOT / "corpus")): q.read_text(encoding="utf-8", errors="ignore")
        for q in (ROOT / "corpus").rglob("*") if q.suffix in (".md", ".txt", ".eml", ".csv")}
docs.update({f"(facts of job {j['id']})": json.dumps(j.get("facts", [])) for j in load_jobs(V)})
for q in qs + H:
    if q["type"] == "calculation":
        for nchk in q["check"].get("numbers", []):
            val = f"{nchk['value']:,.0f}"
            hits = [k for k, t in docs.items() if val in t]
            if hits:
                print(f"WARNING {q['id']}: expected value {val} is stated in {hits} - question is a lookup, not a calculation")
