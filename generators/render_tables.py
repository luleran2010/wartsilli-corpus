"""Render structured documents (CSV/XLSX) from truth, as different departments would.
Run:  python generators/render_tables.py
"""
from pathlib import Path
import yaml, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
T = lambda n: yaml.safe_load((ROOT / f"truth/{n}.yaml").read_text(encoding="utf-8"))
C = ROOT / "corpus"
for d in ("rnd", "procurement", "sales", "sustainability", "meetings"):
    (C / d).mkdir(parents=True, exist_ok=True)

# R&D: test-bench export (engineering style: terse headers, units in header)
for name, p in T("products").items():
    rows = [{"Load_%MCR": k, "SFOC_g/kWh": v, "Fuel": "MGO", "Std": "ISO3046"} for k, v in p["sfoc_g_per_kwh"].items()]
    pd.DataFrame(rows).to_csv(C / f"rnd/testbed_{name}_FAT.csv", index=False)

# Procurement: spend extract (finance style: EUR, no emissions info)
sup = T("suppliers")
pd.DataFrame([{"Vendor ID": s["id"], "Vendor": s["name"], "Commodity": s["category"],
               "Spend EUR": s["spend_eur"], "Qty (t)": s.get("mass_t", "")} for s in sup]
             ).to_excel(C / "procurement/vendor_spend_FY2025.xlsx", index=False, sheet_name="FY2025")

# Sales: order book (sales style: segment names differ from sustainability's)
seg_alias = {"container": "Merchant - Container", "cruise": "Cruise & Ferry", "power_plant": "Energy - Baseload"}
rows = [{"Product": p, "Segment": seg_alias[s], "Units delivered 2025": n}
        for p, segs in T("units_sold").items() for s, n in segs.items() if n]
pd.DataFrame(rows).to_excel(C / "sales/deliveries_2025.xlsx", index=False)

# Sustainability: claim log
pd.DataFrame(T("claims")).to_excel(C / "sustainability/claim_register.xlsx", index=False)
print("tables written:", sorted(str(p.relative_to(C)) for p in C.rglob("*.*")))
