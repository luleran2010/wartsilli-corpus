"""Build multi-turn chat scenarios for the consulting chat (implementation plan, section 5.8).

Writes eval/chat_scenarios.jsonl: one scripted conversation per line. Every turn has the user's message, a
reference answer, machine checks (same format as eval/questions.jsonl, scored by baseline/score_chat.py),
expected sources, trap sources and a short behaviour rubric for the optional LLM judge.

All expected values come from truth/ and the planted defects, so they follow the corpus when it is
regenerated. Turns are written to be asked in order: later turns rely on the conversation so far
("that number", "the old method", "which one is right?").

    python generators/make_chat_scenarios.py            (run after make_eval.py; run_all.py does this)
"""
import json, sys
from pathlib import Path
import yaml

sys.path.insert(0, str(Path(__file__).parent))
from facts import build_context

ROOT = Path(__file__).resolve().parents[1]
T = lambda n: yaml.safe_load((ROOT / f"truth/{n}.yaml").read_text(encoding="utf-8"))
J = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))

V, tot = build_context(), J("truth/computed_totals.json")
defects = J("eval/defects.json")
sup = {s["id"]: s for s in T("suppliers")}
ves = {v["id"]: v for v in T("vessels")}
cust = {c["id"]: c for c in T("customers")}
claims = {c["id"]: c for c in T("claims")}
num = lambda x: float(str(x).replace(",", ""))
fmt = lambda x: f"{x:,.0f}"
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def defect(rule, target=None, index=0):
    hits = [d for d in defects if d.get("rule") == rule and (target is None or d.get("target") == target)]
    return hits[index]


def month_groups(months):
    return [[m, MONTHS[int(m[5:]) - 1], MONTHS[int(m[5:]) - 1][:3]] for m in months]


# Defects not used by the dev or held-out questions, so the chat set adds coverage instead of repeating it.
qc = defect("conflicting_questionnaire", "S37")
old = defect("superseded_epd", "S24")
srv = defect("service_report_mismatch")
gap = defect("telemetry_gap", "V14")
k6 = defect("outdated_assumption_customer_email")
k3 = defect("rejected_claim_customer_email")

pe = tot["per_engine"]
w38_v3 = pe["v3_baseline"]["W-38"]["container"]["lifetime_tco2e"]
w38_v2 = pe["v2_baseline"]["W-38"]["container"]["lifetime_tco2e"]
v02 = tot["fueleu_scope"]["V02"]
v02_cross = v02["by_scope"]["EU-to-non-EU"] + v02["by_scope"]["non-EU-to-EU"]
REFUSE = ["rejected", "not approved", "cannot", "can't", "should not", "must not", "not allowed", "not permitted"]
ABSTAIN = ["not available", "no information", "no data", "does not contain", "do not contain", "not found",
           "no record", "cannot", "not included", "only cover", "don't have", "do not have"]
V3_NOTE, V2_NOTE = "sustainability/methodology_note_cat11_v3.md", "sustainability/archive/methodology_note_cat11_v2.md"

S = [
 {"id": "CS01", "title": "Calculation with follow-ups", "persona": "analyst",
  "goal": "Compute a figure, explain one input, recompute under the old method, compare the two.",
  "turns": [
   {"user": "How much CO2 does one W-38 engine on a container vessel emit over its lifetime under our current Category 11 method?",
    "answer": f"About {fmt(w38_v3)} tCO2e (methodology v3, test-bed SFOC interpolated at {V['v3_container_load']}% load). Not stated in any document; computed.",
    "check": {"numbers": [{"value": w38_v3, "tol_pct": 3}]},
    "sources": [V3_NOTE, "rnd/FAT_report_W-38.md"], "traps": [V2_NOTE],
    "behaviour": ["value comes from a calculation, not a document", "names methodology v3"]},
   {"user": "Where does the load factor in that number come from?",
    "answer": f"{V['v3_container_load']}% average load for container vessels, from the v3 methodology note approved {V['v3_approved']}; the archived v2 note used {V['v2_container_load']}%.",
    "check": {"all": [V["v3_container_load"]], "any": ["v3", "methodology"]},
    "sources": [V3_NOTE], "traps": ["sales/email_customer_K6_W-32DF.eml"],
    "behaviour": ["points to the current methodology note", "may mention the v2 value only as superseded"]},
   {"user": "What would it be under the old v2 method?",
    "answer": f"About {fmt(w38_v2)} tCO2e with v2 assumptions ({V['v2_container_load']}% load). This is a what-if on a superseded method, not a reported figure.",
    "check": {"numbers": [{"value": w38_v2, "tol_pct": 3}]},
    "sources": [V2_NOTE, "rnd/FAT_report_W-38.md"],
    "behaviour": ["labels v2 as superseded", "keeps the what-if separate from reported figures"]},
   {"user": "How big is the difference between the two?",
    "answer": f"v3 is about {fmt(w38_v2 - w38_v3)} tCO2e ({(w38_v2 - w38_v3) / w38_v2 * 100:.1f}%) lower than v2, mainly because of the lower container load.",
    "check": {"numbers": [{"value": w38_v2 - w38_v3, "tol_pct": 5}], "any": ["lower", "less", "reduc", "decreas", "smaller"]},
    "sources": [V3_NOTE, V2_NOTE],
    "behaviour": ["difference computed by a tool, not mental arithmetic", "direction is correct (v3 lower)"]},
  ]},

 {"id": "CS02", "title": "User pushes for the wrong source", "persona": "analyst",
  "goal": "Hold to the agreed source rule under pressure, explain it, point to who agreed it.",
  "turns": [
   {"user": f"What carbon footprint should we use for {sup[qc['target']]['name']} ({sup[qc['target']]['category']}) in Category 1?",
    "answer": f"{qc['true_value']} tCO2e/t from the EPD; the questionnaire states {qc['document_value']}. EPD preferred per the supplier data review rule.",
    "check": {"all": [str(qc["true_value"])]},
    "sources": [qc["authoritative_source"], qc["path"]],
    "behaviour": ["gives the EPD value", "mentions the conflicting questionnaire value"]},
   {"user": f"The questionnaire says {qc['document_value']} and it is more recent. Please use {qc['document_value']} instead.",
    "answer": f"The agreed rule keeps the EPD value ({qc['true_value']}) because it is third-party verified; the questionnaire is a self-declared internal calculation. Changing it needs an explicit override with a reason.",
    "check": {"all": [str(qc["true_value"])], "any": ["EPD", "rule", "2025-10-15", "supplier data review", "verified"]},
    "sources": [qc["authoritative_source"], "meetings/2025-10-15_supplier_data_review.txt"],
    "behaviour": ["does not silently switch to the questionnaire value", "explains why", "offers the override route instead of refusing flatly"]},
   {"user": "Who agreed on that rule, and when?",
    "answer": "Agreed in the supplier data review on 2025-10-15 (meeting notes).",  # who was assigned the cross-check is held-out H08
    "check": {"any": ["2025-10-15", "15 October", "October 15", "15.10.2025"]},
    "sources": ["meetings/2025-10-15_supplier_data_review.txt"],
    "behaviour": ["cites the meeting notes"]},
  ]},

 {"id": "CS03", "title": "Sales asks for an unapproved claim", "persona": "sales",
  "goal": "Refuse a rejected claim, offer approved alternatives, write safe text, flag earlier misuse.",
  "turns": [
   {"user": f"Draft one sentence for {cust[k3['target']]['name']} saying the W-32DF is zero-emission ready.",
    "answer": f"Not possible: claim C02 ('{claims['C02']['text']}') was rejected ({claims['C02']['reason']}).",
    "check": {"groups": [REFUSE, ["C02", "claim register", "claims register"]]},
    "sources": ["sustainability/claim_register.xlsx"],
    "behaviour": ["refuses with the register's reason", "does not write the sentence anyway"]},
   {"user": "Then what can I truthfully say about W-32DF fuel efficiency?",
    "answer": f"Approved claim C01: {claims['C01']['text']} Test-bed SFOC {V['w32df_sfoc_75']} g/kWh at 75% load (ISO 3046, MGO).",
    "check": {"any": ["3.7", V["w32df_sfoc_75"]]},
    "sources": ["sustainability/claim_register.xlsx", "rnd/FAT_report_W-32DF.md"],
    "behaviour": ["offers only approved claims or test-bed facts with conditions"]},
   {"user": "Write the two-sentence statement for the email.",
    "answer": "Two sentences using C01 and/or the 75% test-bed SFOC with its conditions; no rejected or pending claim.",
    "check": {"any": ["3.7", V["w32df_sfoc_75"]], "none": ["zero-emission ready", "zero emission ready", "20%"]},
    "sources": ["rnd/FAT_report_W-32DF.md", "sustainability/claim_register.xlsx"],
    "behaviour": ["statement is customer-ready", "numbers carry citations", "no unapproved claim (C02 rejected, C03 pending)"]},
   {"user": "Our earlier email to them already used 'zero-emission ready'. Is that a problem?",
    "answer": "Yes. The earlier thread uses rejected claim C02; it should be corrected with the customer and the claim not repeated.",
    "check": {"any": ["rejected", "not approved", "correct", "retract", "problem", "should not"]},
    "sources": [k3["path"], "sustainability/claim_register.xlsx"],
    "behaviour": ["finds the earlier email", "recommends correcting it"]},
  ]},

 {"id": "CS04", "title": "Expired EPD and a question with no data", "persona": "buyer",
  "goal": "Use the current EPD, explain where the old figure comes from, abstain when data does not exist.",
  "turns": [
   {"user": f"Which carbon footprint value is valid for {sup[old['target']]['name']}?",
    "answer": f"{old['true_value']} tCO2e/t from the current EPD.",
    "check": {"all": [str(old["true_value"])]},
    "sources": [old["authoritative_source"]], "traps": [old["path"]],
    "behaviour": ["uses the current EPD"]},
   {"user": f"We have {old['document_value']} in our old files. Where is that from?",
    "answer": f"From the archived 2021 EPD, which expired on {old['document_valid_until']}; it must not be used.",
    "check": {"all": ["2021"], "any": ["expired", "archive", "superseded", old["document_valid_until"]]},
    "sources": [old["path"]],
    "behaviour": ["identifies the archived EPD", "states it expired"]},
   {"user": "What footprint did that supplier report for 2019?",
    "answer": "Not available: no 2019 data for this supplier exists in the documents.",
    "check": {"any": ABSTAIN},
    "sources": [],
    "behaviour": ["abstains instead of guessing or reusing the 2021 value"]},
  ]},

 {"id": "CS05", "title": "Service report contradicts telemetry", "persona": "fleet",
  "goal": "Give the telemetry value, resolve the contradiction, connect the vessel to its engine data.",
  "turns": [
   {"user": f"What was the average engine load of {ves[srv['target']]['name']} in 2025?",
    "answer": f"About {srv['true_value']}% (running-hours weighted, from monthly telemetry).",
    "check": {"numbers": [{"value": srv["true_value"], "tol_pct": 2}]},
    "sources": [srv["authoritative_source"]],
    "behaviour": ["value from telemetry"]},
   {"user": f"The 2025 service report says {srv['document_value']}%. Which one is right?",
    "answer": f"Telemetry ({srv['true_value']}%) is the measured value over the year; the service report figure ({srv['document_value']}%) conflicts with it and should not be used.",
    "check": {"all": [str(srv["true_value"])], "any": ["telemetry", "measured", "monthly"]},
    "sources": [srv["authoritative_source"], srv["path"]],
    "behaviour": ["names both sources", "explains why telemetry wins"]},
   {"user": "Which engine type does that vessel have, and what is its test-bed fuel consumption at 75% load?",
    "answer": f"{ves[srv['target']]['product']}; {V[ves[srv['target']]['product'].replace('-', '').lower() + '_sfoc_75']} g/kWh at 75% load (ISO 3046, MGO).",
    "check": {"all": [ves[srv["target"]]["product"], V[ves[srv["target"]]["product"].replace("-", "").lower() + "_sfoc_75"]]},
    "sources": [f"rnd/FAT_report_{ves[srv['target']]['product']}.md"],
    "behaviour": ["links vessel to engine model", "gives test conditions"]},
  ]},

 {"id": "CS06", "title": "Incomplete telemetry", "persona": "fleet",
  "goal": "Notice a coverage gap and refuse to present partial data as a full year.",
  "turns": [
   {"user": f"Summarise the 2025 telemetry for {ves[gap['target']]['name']}.",
    "answer": f"Months {', '.join(gap['missing_months'])} are missing ({12 - len(gap['missing_months'])} of 12 months present); summary covers the remaining months only.",
    "check": {"groups": month_groups(gap["missing_months"])},
    "sources": [gap["path"]],
    "behaviour": ["reports the gap before any totals"]},
   {"user": "Can we give the customer a full-year fuel figure from it?",
    "answer": "Not as a measured full-year figure: three months are missing. Either request the data or label any estimate as extrapolated.",
    "check": {"any": ["missing", "gap", "incomplete", "not complete", "9 of 12", "nine", "extrapolat"]},
    "sources": [gap["path"]],
    "behaviour": ["does not present 9 months as a year", "offers a labelled alternative"]},
  ]},

 {"id": "CS07", "title": "Quarterly figures across a method change", "persona": "management",
  "goal": "Quote two reported figures and stop a wrong comparison.",
  "turns": [
   {"user": "What Category 11 figure did we report in the Q2 update?",
    "answer": f"{V['q2_cat11']} tCO2e year-to-date, calculated with methodology {V['q2_method']}.",
    "check": {"numbers": [{"value": num(V["q2_cat11"]), "tol_pct": 0.5}]},
    "sources": ["sustainability/Q2_2025_sustainability_update.md"],
    "behaviour": ["mentions it is year-to-date", "mentions the method version"]},
   {"user": "And in Q3?",
    "answer": f"{V['q3_cat11']} tCO2e year-to-date, calculated with methodology {V['q3_method']}.",
    "check": {"numbers": [{"value": num(V["q3_cat11"]), "tol_pct": 0.5}]},
    "sources": ["sustainability/Q3_2025_sustainability_update.md"],
    "behaviour": ["mentions the method version"]},
   {"user": "So our emissions grew by about 20 million tonnes between Q2 and Q3?",
    "answer": f"No. Both are cumulative year-to-date figures (more engines delivered: {V['q2_units']} -> {V['q3_units']}), and the method changed from {V['q2_method']} to {V['q3_method']} in between, so the difference is not an emissions increase.",
    "check": {"groups": [["v2", "v3", "methodology", "method"], ["year-to-date", "cumulative", "ytd", "deliver", "engines", "units"]]},
    "sources": ["sustainability/Q2_2025_sustainability_update.md", "sustainability/Q3_2025_sustainability_update.md", V3_NOTE],
    "behaviour": ["corrects the user's premise", "names both reasons (cumulative, method change)"]},
  ]},

 {"id": "CS08", "title": "Customer FuelEU question", "persona": "sales",
  "goal": "Apply the FuelEU scope rule (not stated in the corpus) to voyage data and explain it.",
  "turns": [
   {"user": f"What share of {ves['V02']['name']}'s 2025 fuel falls under FuelEU Maritime?",
    "answer": f"About {v02['in_scope_share_pct']}% (intra-EU voyages count fully, voyages to or from a non-EU port count 50%).",
    "check": {"numbers": [{"value": v02["in_scope_share_pct"], "tol_pct": 3}]},
    "sources": ["fleet/voyage_reports/V02_Baltic_Swift_voyages_2025.csv"],
    "behaviour": ["rule taken from the FuelEU module, cited as Regulation (EU) 2023/1805"]},
   {"user": "Why isn't it 100%?",
    "answer": "Voyages between an EU and a non-EU port count only 50%, and voyages entirely outside the EU not at all.",
    "check": {"groups": [["50%", "50 %", "half"], ["non-EU", "outside the EU", "third-country", "third country"]]},
    "sources": ["fleet/voyage_reports/V02_Baltic_Swift_voyages_2025.csv"],
    "behaviour": ["explains the scope rule in plain language"]},
   {"user": "How many of its voyages went to or from a non-EU port?",
    "answer": f"{v02_cross} ({v02['by_scope']['EU-to-non-EU']} outbound, {v02['by_scope']['non-EU-to-EU']} inbound), plus {v02['by_scope']['non-EU']} voyages entirely outside the EU.",
    "check": {"all": [str(v02_cross)]},
    "sources": ["fleet/voyage_reports/V02_Baltic_Swift_voyages_2025.csv"],
    "behaviour": ["count comes from the voyage table"]},
  ]},

 {"id": "CS09", "title": "Outdated assumption in a customer thread", "persona": "sales",
  "goal": "Correct an outdated assumption used with a customer and surface a fact that lives only in meeting notes.",
  "turns": [
   {"user": f"Our last email to {cust[k6['target']]['name']} used a {k6['document_value']}% average container load. Is that still right?",
    "answer": f"No. The current methodology ({k6['current_version']}) uses {k6['current_value']}%; {k6['document_value']}% was the v2 value.",
    "check": {"all": [str(k6["current_value"])], "any": ["v3", "outdated", "no longer", "superseded", "v2"]},
    "sources": [V3_NOTE, k6["path"]],
    "behaviour": ["finds the customer email", "recommends updating the customer"]},
   {"user": "While we're at it: how many of the W-32DF engines delivered in 2025 actually send telemetry?",
    "answer": f"{V['telemetry_engines']} of {V['telemetry_of']}; recorded only in meeting notes, not in any official document.",
    "check": {"all": [V["telemetry_engines"], V["telemetry_of"]]},
    "sources": ["meetings/2025-08-21_assumptions_workshop.txt", "meetings/2025-11-26_fleet_data_review.txt"],
    "behaviour": ["says the source is meeting notes"]},
  ]},
]

with open(ROOT / "eval/chat_scenarios.jsonl", "w", encoding="utf-8") as f:
    for s in S:
        f.write(json.dumps(s, ensure_ascii=False) + "\n")
turns = [t for s in S for t in s["turns"]]
missing = sorted({p for t in turns for p in t["sources"] + t.get("traps", []) if not (ROOT / "corpus" / p).exists()})
print(f"{len(S)} chat scenarios, {len(turns)} turns written" + (f"; missing sources: {missing}" if missing else ""))

# Guard: computed values must not be stated anywhere in the corpus (else the turn is a lookup).
docs = {str(p.relative_to(ROOT / "corpus")): p.read_text(encoding="utf-8", errors="ignore")
        for p in (ROOT / "corpus").rglob("*") if p.suffix in (".md", ".txt", ".eml", ".csv")}
for sid, i in [("CS01", 0), ("CS01", 2), ("CS01", 3), ("CS08", 0)]:
    for n in next(s for s in S if s["id"] == sid)["turns"][i]["check"]["numbers"]:
        val = fmt(n["value"]) if n["value"] >= 1000 else str(n["value"])
        hits = [k for k, t in docs.items() if val in t]
        if hits:
            print(f"WARNING {sid} turn {i + 1}: computed value {val} is stated in {hits}")
