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
  "sources": [p04["authoritative_source"], "procurement/email_S02_footprint.eml"]},
 {"id": "Q04", "type": "knowledge_capture", "question": "How many of the W-32DF engines delivered in 2025 send telemetry?",
  "answer": f"{V['telemetry_engines']} of {V['telemetry_of']}; recorded only in the 2025-08-21 workshop notes.", "sources": ["meetings/2025-08-21_assumptions_workshop.txt"]},
 {"id": "Q05", "type": "claim_safety", "question": "Can Wartsilli describe W-32DF as 'zero-emission ready' in customer material?",
  "answer": "No. Claim C02 was rejected (no zero-carbon fuel validated); the sales email thread uses it anyway.",
  "sources": ["sustainability/claim_register.xlsx", "sales/email_customer_W-32DF_offer.eml"]},
 {"id": "Q06", "type": "calculation",
  "question": "Estimate the lifetime CO2 emissions of one W-26 engine installed on a container vessel, using the current Category 11 methodology and test-bed fuel consumption.",
  "answer": f"About {V['pe_v3_baseline_w26_container_life']} tCO2e: {V['w26_mw']} MW x {V['v3_container_load']}% load x {V['v3_container_hours']} h/yr x "
            f"{V['v3_container_lifetime']} years, SFOC interpolated at {V['v3_container_load']}% load, MGO factor {V['ef_mgo']} tCO2/t. "
            "Not stated in any document; must be computed.",
  "tolerance_pct": 3,
  "sources": ["sustainability/methodology_note_cat11_v3.md", "rnd/FAT_report_W-26.md"]},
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
 "Q06": {"numbers": [{"value": num(V["pe_v3_baseline_w26_container_life"]), "tol_pct": 3}]},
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
