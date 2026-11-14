"""Generate the Wartsilli ground-truth dataset (the answer key).

Everything numeric lives here; documents are later rendered FROM this truth.
Run:  python generators/gen_truth.py
"""
import json, random
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
rng = random.Random(SEED)
anchors = yaml.safe_load((ROOT / "config/anchors.yaml").read_text(encoding="utf-8"))
P = anchors["perturbation_pct"] / 100


def perturb(x, nd=0):
    v = x * (1 + rng.uniform(-P, P))
    return round(v, nd) if nd else int(round(v))


def sfoc_at(curve, load_pct):
    pts = sorted((int(k), v) for k, v in curve.items())
    for (l0, s0), (l1, s1) in zip(pts, pts[1:]):
        if l0 <= load_pct <= l1:
            return s0 + (s1 - s0) * (load_pct - l0) / (l1 - l0)
    raise ValueError(load_pct)


# ---------- Products ----------
CURVE_SHIFT = 1 + rng.uniform(-P, P)
prod_shift = {k: rng.uniform(-0.01, 0.01) for k in anchors['products']}
products = {}
for name, a in anchors["products"].items():
    products[name] = {
        "rated_mw": perturb(a["rated_mw"], 1),
        "fuels": a["fuels"],
        # shift the whole curve (company-wide factor + small per-product factor) to keep its U-shape
        "sfoc_g_per_kwh": {k: int(round(v * CURVE_SHIFT * (1 + prod_shift[name]))) for k, v in a["sfoc_g_per_kwh"].items()},
        "sfoc_conditions": "ISO 3046, MGO / diesel-equivalent, test bed",
        **({"methane_slip_g_per_kwh": perturb(a["methane_slip_g_per_kwh"], 1)}
           if "methane_slip_g_per_kwh" in a else {}),
    }

# ---------- Group 1: downstream assumptions (versioned) ----------
assumptions = {
    "current_version": "v3",
    "versions": {
        "v2": {"approved": "2024-03-15", "segments": {
            "container":   {"hours_per_year": 6000, "avg_load_pct": 70, "lifetime_years": 25},
            "cruise":      {"hours_per_year": 5500, "avg_load_pct": 60, "lifetime_years": 25},
            "power_plant": {"hours_per_year": 4000, "avg_load_pct": 80, "lifetime_years": 25}}},
        "v3": {"approved": "2025-09-30",
               "change_reason": "Fleet telemetry showed lower container load; power-plant lifetime aligned with service contracts",
               "segments": {
            "container":   {"hours_per_year": 6000, "avg_load_pct": 65, "lifetime_years": 25},
            "cruise":      {"hours_per_year": 5500, "avg_load_pct": 60, "lifetime_years": 25},
            "power_plant": {"hours_per_year": 4000, "avg_load_pct": 80, "lifetime_years": 30}}},
    },
}
units_sold = {
    "W-26":   {"container": 18, "cruise": 6, "power_plant": 0},
    "W-32DF": {"container": 10, "cruise": 8, "power_plant": 12},
}
fuel_scenarios = {  # share of LNG over lifetime for dual-fuel engines
    "baseline":   {"W-32DF": {"LNG": 0.40, "MGO": 0.60}},
    "transition": {"W-32DF": {"LNG": 0.70, "MGO": 0.30}},
}


def cat11(version, scenario):
    seg = assumptions["versions"][version]["segments"]
    ef, gwp = anchors["emission_factors"], anchors["gwp100_ch4"]
    out = {}
    for pname, segs in units_sold.items():
        p = products[pname]
        total = 0.0
        for s, n in segs.items():
            if not n:
                continue
            a = seg[s]
            kwh = n * p["rated_mw"] * 1000 * a["avg_load_pct"] / 100 * a["hours_per_year"] * a["lifetime_years"]
            fuel_t = kwh * sfoc_at(p["sfoc_g_per_kwh"], a["avg_load_pct"]) / 1e6
            mix = fuel_scenarios[scenario].get(pname, {"MGO": 1.0})
            co2 = sum(fuel_t * share * ef[f] for f, share in mix.items())
            ch4 = kwh * mix.get("LNG", 0) * p.get("methane_slip_g_per_kwh", 0) / 1e6 * gwp
            total += co2 + ch4
        out[pname] = round(total)
    out["total"] = sum(out.values())
    return out


def per_engine(version, scenario):
    """Lifetime tCO2e of ONE engine per product and segment (for tender answers)."""
    seg = assumptions["versions"][version]["segments"]
    ef, gwp = anchors["emission_factors"], anchors["gwp100_ch4"]
    out = {}
    for pname, p in products.items():
        mix = fuel_scenarios[scenario].get(pname, {"MGO": 1.0})
        out[pname] = {}
        for s, a in seg.items():
            kwh = p["rated_mw"] * 1000 * a["avg_load_pct"] / 100 * a["hours_per_year"] * a["lifetime_years"]
            fuel_t = kwh * sfoc_at(p["sfoc_g_per_kwh"], a["avg_load_pct"]) / 1e6
            co2 = sum(fuel_t * sh * ef[f] for f, sh in mix.items())
            ch4 = kwh * mix.get("LNG", 0) * p.get("methane_slip_g_per_kwh", 0) / 1e6 * gwp
            out[pname][s] = {"lifetime_tco2e": round(co2 + ch4), "lifetime_fuel_t": round(fuel_t),
                             "annual_tco2e": round((co2 + ch4) / a["lifetime_years"])}
    return out


# ---------- Group 2: suppliers ----------
categories = [("castings", "mass", 2.0), ("steel", "mass", 2.0), ("turbochargers", "mass", 6.5),
              ("electronics", "spend", 0.35), ("fuel_injection", "mass", 5.0)]
suppliers = []
for i in range(10):
    cat, basis, generic = categories[i % len(categories)]
    has_pcf = rng.random() < 0.35
    s = {"id": f"S{i+1:02d}", "name": f"Supplier {chr(65+i)} Oy", "category": cat,
         "spend_eur": rng.randrange(1_000_000, 20_000_000, 50_000), "basis": basis,
         "generic_factor": generic,
         "generic_factor_unit": "tCO2e/t" if basis == "mass" else "kgCO2e/EUR"}
    if basis == "mass":
        s["mass_t"] = rng.randrange(200, 6000, 10)
    if has_pcf:
        s["pcf"] = {"value": round(generic * rng.uniform(0.5, 0.85), 2), "unit": s["generic_factor_unit"],
                    "document": "EPD", "valid_until": "2027-12-31"}
    suppliers.append(s)


def cat1():
    rows, total, primary_spend = [], 0.0, 0
    for s in suppliers:
        f = s["pcf"]["value"] if "pcf" in s else s["generic_factor"]
        e = s["mass_t"] * f if s["basis"] == "mass" else s["spend_eur"] * f / 1000
        rows.append({"id": s["id"], "tco2e": round(e), "data_type": "primary" if "pcf" in s else "secondary"})
        total += e
        primary_spend += s["spend_eur"] if "pcf" in s else 0
    spend = sum(s["spend_eur"] for s in suppliers)
    return {"by_supplier": rows, "total": round(total), "primary_data_coverage_pct": round(100 * primary_spend / spend, 1)}


# ---------- Group 3: internal claims & methodology ----------
p32 = products["W-32DF"]
claims = [
    {"id": "C01", "status": "approved", "approved_by": "Head of Sustainability", "date": "2025-10-14",
     "text": f"At 75% load, W-32DF uses {round(100*(1-p32['sfoc_g_per_kwh'][75]/products['W-26']['sfoc_g_per_kwh'][75]),1)}% less fuel per kWh than W-26.",
     "basis": "Test-bed SFOC, ISO 3046, MGO", "type": "product comparison"},
    {"id": "C02", "status": "rejected", "date": "2025-10-20",
     "text": "W-32DF is a zero-emission ready engine.",
     "reason": "No zero-carbon fuel validated; capability claim without reduction evidence."},
    {"id": "C03", "status": "pending", "date": "2025-11-03",
     "text": "Switching to LNG cuts lifecycle GHG emissions by 20%.",
     "reason": "Methane slip not yet included in calculation."},
]
methodology = {"category_11": {"current": "v3", "boundary": "direct use-phase, tank-to-wake + methane slip",
                               "gwp_source": "IPCC AR6", "assumptions_ref": "assumptions.yaml"}}

computed = {
    "category_11_tco2e": {f"{v}_{sc}": cat11(v, sc) for v in ("v2", "v3") for sc in fuel_scenarios},
    "category_1_tco2e": cat1(),
    "per_engine": {f"{v}_{sc}": per_engine(v, sc) for v in ("v2", "v3") for sc in fuel_scenarios},
}

out = ROOT / "truth"
out.mkdir(exist_ok=True)
for name, obj in [("products", products), ("assumptions", assumptions), ("units_sold", units_sold),
                  ("fuel_scenarios", fuel_scenarios), ("suppliers", suppliers), ("claims", claims),
                  ("methodology", methodology)]:
    (out / f"{name}.yaml").write_text(yaml.safe_dump(obj, sort_keys=False, allow_unicode=True), encoding="utf-8")
(out / "computed_totals.json").write_text(json.dumps(computed, indent=2), encoding="utf-8")
print(json.dumps({k: v for k, v in computed["category_11_tco2e"].items()}, indent=1))
print("Cat1 total:", computed["category_1_tco2e"]["total"], "coverage %:", computed["category_1_tco2e"]["primary_data_coverage_pct"])
