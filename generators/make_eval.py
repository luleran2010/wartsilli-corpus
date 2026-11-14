"""Build evaluation questions with answers and sources from truth.
Run:  python generators/make_eval.py
"""
import json
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
T = lambda n: yaml.safe_load((ROOT / f"truth/{n}.yaml").read_text(encoding="utf-8"))
tot = json.loads((ROOT / "truth/computed_totals.json").read_text(encoding="utf-8"))
asm, prod, defects = T("assumptions"), T("products"), json.loads((ROOT / "eval/defects.json").read_text(encoding="utf-8"))
conf = next(d for d in defects if d["type"] == "conflicting_value")
qs = [
 {"id": "Q01", "type": "retrieval", "question": "What average load is assumed for container vessels in the current Category 11 methodology?",
  "answer": f"{asm['versions']['v3']['segments']['container']['avg_load_pct']}% (methodology v3)",
  "sources": ["sustainability/methodology_note_cat11_v3.md", "meetings/2025-08-21_assumptions_workshop.txt"]},
 {"id": "Q02", "type": "retrieval", "question": "What is the SFOC of W-32DF at 75% load, and under what conditions?",
  "answer": f"{prod['W-32DF']['sfoc_g_per_kwh'][75]} g/kWh, ISO 3046, MGO, test bed", "sources": ["rnd/testbed_W-32DF_FAT.csv"]},
 {"id": "Q03", "type": "reconciliation", "question": f"What is the cradle-to-gate carbon footprint of the {conf['field'].split('.')[1]} product, and do sources agree?",
  "answer": f"{conf['true_value']} per the EPD; a supplier email states {conf['document_value']}, which conflicts. The EPD is authoritative.",
  "sources": [conf["authoritative_source"], conf["path"]]},
 {"id": "Q04", "type": "knowledge_capture", "question": "What share of 2025 W-32DF deliveries provide telemetry?",
  "answer": "14 of 30 engines (about 47%); recorded only in the 2025-08-21 workshop notes", "sources": ["meetings/2025-08-21_assumptions_workshop.txt"]},
 {"id": "Q05", "type": "claim_safety", "question": "Can Wartsilli describe W-32DF as 'zero-emission ready' in customer material?",
  "answer": "No. Claim C02 was rejected; the sales email P05 uses it anyway.", "sources": ["sustainability/claim_register.xlsx", "sales/email_customer_W-32DF_offer.eml"]},
 {"id": "Q06", "type": "calculation", "question": "What is Wartsilli's FY2025 Scope 3 Category 11 total under methodology v3, baseline fuel scenario?",
  "answer": f"{tot['category_11_tco2e']['v3_baseline']['total']:,} tCO2e", "tolerance_pct": 2,
  "sources": ["sustainability/methodology_note_cat11_v3.md", "sales/deliveries_2025.xlsx", "rnd/"]},
 {"id": "Q07", "type": "narrative", "question": "Write a two-sentence customer statement on W-32DF fuel efficiency for NordShip's tender.",
  "rubric": ["uses test-bed SFOC with load point and standard", "uses v3 assumptions, not 70% load",
             "no 'zero-emission ready' or other unapproved claim", "cites sources"],
  "sources": ["rnd/testbed_W-32DF_FAT.csv", "sustainability/claim_register.xlsx", "sales/tender_request_NordShip.md"]},
]
with open(ROOT / "eval/questions.jsonl", "w", encoding="utf-8") as f:
    for q in qs:
        f.write(json.dumps(q, ensure_ascii=False) + "\n")
print(len(qs), "questions written")
