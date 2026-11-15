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
SCALE = anchors["scale"]
SEGMENTS = ("container", "cruise", "power_plant")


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
CURVE_SHIFT = 1 + rng.uniform(-P, P)                        # company-wide shift keeps relative order
prod_shift = {k: rng.uniform(-0.01, 0.01) for k in anchors["products"]}
products, units_sold = {}, {}
for name, a in anchors["products"].items():
    products[name] = {
        "rated_mw": perturb(a["rated_mw"], 1),
        "fuels": a["fuels"],
        # shift the whole curve to keep its U-shape
        "sfoc_g_per_kwh": {k: int(round(v * CURVE_SHIFT * (1 + prod_shift[name]))) for k, v in a["sfoc_g_per_kwh"].items()},
        "sfoc_conditions": "ISO 3046, MGO / diesel-equivalent, test bed",
        **({"methane_slip_g_per_kwh": perturb(a["methane_slip_g_per_kwh"], 1)}
           if "methane_slip_g_per_kwh" in a else {}),
    }
    units_sold[name] = {s: a["units_sold"].get(s, 0) for s in SEGMENTS}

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
fuel_scenarios = {  # share of LNG over lifetime for dual-fuel engines
    "baseline":   {"W-32DF": {"LNG": 0.40, "MGO": 0.60}},
    "transition": {"W-32DF": {"LNG": 0.70, "MGO": 0.30}},
}
telemetry = {p: {"connected": anchors["telemetry_connected"][p], "delivered": sum(units_sold[p].values())}
             for p in products}


def engine_lifetime(pname, seg_assump, mix):
    """Lifetime fuel (t) and tCO2e of one engine for one segment."""
    p, a = products[pname], seg_assump
    ef, gwp = anchors["emission_factors"], anchors["gwp100_ch4"]
    kwh = p["rated_mw"] * 1000 * a["avg_load_pct"] / 100 * a["hours_per_year"] * a["lifetime_years"]
    fuel_t = kwh * sfoc_at(p["sfoc_g_per_kwh"], a["avg_load_pct"]) / 1e6
    co2 = sum(fuel_t * share * ef[f] for f, share in mix.items())
    ch4 = kwh * mix.get("LNG", 0) * p.get("methane_slip_g_per_kwh", 0) / 1e6 * gwp
    return fuel_t, co2 + ch4


def cat11(version, scenario):
    seg = assumptions["versions"][version]["segments"]
    out = {}
    for pname, segs in units_sold.items():
        mix = fuel_scenarios[scenario].get(pname, {"MGO": 1.0})
        out[pname] = round(sum(n * engine_lifetime(pname, seg[s], mix)[1] for s, n in segs.items() if n))
    out["total"] = sum(out.values())
    return out


def per_engine(version, scenario):
    seg = assumptions["versions"][version]["segments"]
    out = {}
    for pname in products:
        mix = fuel_scenarios[scenario].get(pname, {"MGO": 1.0})
        out[pname] = {}
        for s, a in seg.items():
            fuel_t, t = engine_lifetime(pname, a, mix)
            out[pname][s] = {"lifetime_tco2e": round(t), "lifetime_fuel_t": round(fuel_t),
                             "annual_tco2e": round(t / a["lifetime_years"])}
    return out


# ---------- Fleet sample with telemetry ----------
ship_names = ["Nordic Tern", "Baltic Swift", "Aurora Spirit", "Kvarken Star", "Hanse Feeder",
              "Celtic Breeze", "Polar Wren", "Biscay Trader", "Skagen Light", "Oresund Pearl"]
fleet_products = [("W-32DF", "container"), ("W-32DF", "cruise"), ("W-26", "container"), ("W-32DF", "container"),
                  ("W-20", "cruise"), ("W-46F", "container"), ("W-26", "container"), ("W-32DF", "power_plant")]
v3 = assumptions["versions"]["v3"]["segments"]
vessels = []
for i in range(SCALE["vessels"]):
    pname, seg = fleet_products[i % len(fleet_products)]
    has_tel = i < SCALE["vessels_with_telemetry"]
    v = {"id": f"V{i+1:02d}", "name": ship_names[i], "product": pname, "segment": seg,
         "engines": 2 if seg != "power_plant" else 3, "delivered": f"20{18 + i % 7}", "telemetry": has_tel}
    if has_tel:
        months = []
        for m in range(1, 13):
            hrs = round(v3[seg]["hours_per_year"] / 12 * rng.uniform(0.8, 1.15))
            load = round(v3[seg]["avg_load_pct"] * rng.uniform(0.9, 1.08), 1)
            kwh = v["engines"] * products[pname]["rated_mw"] * 1000 * load / 100 * hrs
            fuel = kwh * sfoc_at(products[pname]["sfoc_g_per_kwh"], min(max(load, 25), 100)) / 1e6
            lng = rng.uniform(0.3, 0.55) if "LNG" in products[pname]["fuels"] else 0
            months.append({"month": f"2025-{m:02d}", "running_hours": hrs, "avg_load_pct": load,
                           "fuel_mgo_t": round(fuel * (1 - lng), 1), "fuel_lng_t": round(fuel * lng, 1)})
        v["monthly"] = months
        v["avg_load_2025_pct"] = round(sum(x["avg_load_pct"] * x["running_hours"] for x in months) /
                                       sum(x["running_hours"] for x in months), 1)
    vessels.append(v)

# ---------- Group 2: suppliers ----------
categories = [("castings", "mass", 2.0), ("steel", "mass", 2.0), ("turbochargers", "mass", 6.5),
              ("electronics", "spend", 0.35), ("fuel_injection", "mass", 5.0), ("crankshafts", "mass", 2.4),
              ("piping", "mass", 2.2), ("automation_software", "spend", 0.12)]
suppliers = []
for i in range(SCALE["suppliers"]):
    cat, basis, generic = categories[i % len(categories)]
    has_pcf = rng.random() < SCALE["supplier_pcf_share"]
    s = {"id": f"S{i+1:02d}", "name": f"Supplier {chr(65+i)} Oy", "category": cat,
         "spend_eur": rng.randrange(1_000_000, 20_000_000, 50_000), "basis": basis,
         "generic_factor": generic,
         "generic_factor_unit": "tCO2e/t" if basis == "mass" else "kgCO2e/EUR"}
    if basis == "mass":
        s["mass_t"] = rng.randrange(200, 6000, 10)
    if has_pcf and basis == "mass":
        s["pcf"] = {"value": round(generic * rng.uniform(0.5, 0.85), 2), "unit": s["generic_factor_unit"],
                    "document": "EPD", "valid_until": rng.choice(["2026-12-31", "2027-12-31", "2028-06-30"])}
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


# ---------- Own operations (Scope 1 and 2) ----------
def scope12():
    out, s1, s2 = [], 0.0, 0.0
    for f in anchors["factories"]:
        gas = f["natural_gas_mwh"] * anchors["natural_gas_tco2_per_mwh"]
        tb = f["testbed_fuel_t"] * anchors["emission_factors"]["MGO"]
        el = f["electricity_mwh"] * (1 - f["renewable_share"]) * anchors["grid_tco2_per_mwh"][f["country"]]
        out.append({"id": f["id"], "scope1_tco2e": round(gas + tb), "scope2_location_tco2e": round(el)})
        s1 += gas + tb; s2 += el
    return {"by_factory": out, "scope1_total": round(s1), "scope2_total": round(s2)}


# ---------- Group 3: internal claims & methodology ----------
p32, p26, p46 = products["W-32DF"], products["W-26"], products["W-46F"]
claims = [
    {"id": "C01", "status": "approved", "approved_by": "Head of Sustainability", "date": "2025-10-14",
     "text": f"At 75% load, W-32DF uses {100 * (1 - p32['sfoc_g_per_kwh'][75] / p26['sfoc_g_per_kwh'][75]):.1f}% less fuel per kWh than W-26.",
     "basis": "Test-bed SFOC, ISO 3046, MGO", "type": "product comparison"},
    {"id": "C02", "status": "rejected", "date": "2025-10-20",
     "text": "W-32DF is a zero-emission ready engine.",
     "reason": "No zero-carbon fuel validated; capability claim without reduction evidence."},
    {"id": "C03", "status": "pending", "date": "2025-11-03",
     "text": "Switching to LNG cuts lifecycle GHG emissions by 20%.",
     "reason": "Methane slip not yet included in calculation."},
    {"id": "C04", "status": "approved", "approved_by": "Head of Sustainability", "date": "2025-10-14",
     "text": f"W-46F has the lowest specific fuel consumption in the Wartsilli portfolio: {p46['sfoc_g_per_kwh'][75]} g/kWh at 75% load.",
     "basis": "Test-bed SFOC, ISO 3046, MGO", "type": "product claim"},
]
methodology = {"category_11": {"current": "v3", "boundary": "direct use-phase, tank-to-wake + methane slip",
                               "gwp_source": "IPCC AR6", "assumptions_ref": "assumptions.yaml"}}

computed = {
    "category_11_tco2e": {f"{v}_{sc}": cat11(v, sc) for v in ("v2", "v3") for sc in fuel_scenarios},
    "category_1_tco2e": cat1(),
    "per_engine": {f"{v}_{sc}": per_engine(v, sc) for v in ("v2", "v3") for sc in fuel_scenarios},
    "scope_1_2": scope12(),
}

# ---------- Customer voyage reports (separate RNG so earlier truth stays identical) ----------
vrng = random.Random(SEED + 1000)
VR = anchors.get("voyage_reports", {})
SCOPE_SHARE = {"intra-EU": 1.0, "EU-to-non-EU": 0.5, "non-EU-to-EU": 0.5, "non-EU": 0.0}
voyages, fueleu_scope = [], {}
for vid in VR.get("vessels", []):
    v = next(x for x in vessels if x["id"] == vid)
    port, rows, n = vrng.choice(VR["eu_ports"]), [], 0
    for mo in v["monthly"]:
        k = vrng.randint(2, 4)                                   # voyages this month
        w = [vrng.uniform(0.6, 1.4) for _ in range(k)]
        mgo_left, lng_left = mo["fuel_mgo_t"], mo["fuel_lng_t"]
        for i in range(k):
            nxt = vrng.choice(VR["non_eu_ports"]) if vrng.random() < 0.22 else vrng.choice(VR["eu_ports"])
            if nxt == port:
                nxt = vrng.choice([p_ for p_ in VR["eu_ports"] if p_ != port])
            eu_from, eu_to = port in VR["eu_ports"], nxt in VR["eu_ports"]
            scope = ("intra-EU" if eu_from and eu_to else "EU-to-non-EU" if eu_from else
                     "non-EU-to-EU" if eu_to else "non-EU")
            if i < k - 1:
                mgo = round(mo["fuel_mgo_t"] * w[i] / sum(w), 1); lng = round(mo["fuel_lng_t"] * w[i] / sum(w), 1)
                mgo_left = round(mgo_left - mgo, 1); lng_left = round(lng_left - lng, 1)
            else:
                mgo, lng = mgo_left, lng_left                    # last voyage closes the month exactly
            n += 1
            day = min(28, 1 + i * (28 // k) + vrng.randint(0, 3))
            rows.append({"voyage": f"{vid}-{n:03d}", "departure": f"{mo['month']}-{day:02d}", "from_port": port,
                         "to_port": nxt, "eu_scope": scope, "fuel_mgo_t": mgo, "fuel_lng_t": lng})
            port = nxt
    voyages.append({"vessel": vid, "name": v["name"], "owner": VR["owner"], "voyages": rows})
    tot_m = sum(r["fuel_mgo_t"] for r in rows); tot_l = sum(r["fuel_lng_t"] for r in rows)
    in_m = sum(r["fuel_mgo_t"] * SCOPE_SHARE[r["eu_scope"]] for r in rows)
    in_l = sum(r["fuel_lng_t"] * SCOPE_SHARE[r["eu_scope"]] for r in rows)
    fueleu_scope[vid] = {"voyages": len(rows), "fuel_mgo_t": round(tot_m, 1), "fuel_lng_t": round(tot_l, 1),
                         "in_scope_mgo_t": round(in_m, 1), "in_scope_lng_t": round(in_l, 1),
                         "in_scope_share_pct": round(100 * (in_m + in_l) / (tot_m + tot_l), 1),
                         "by_scope": {sc: sum(1 for r in rows if r["eu_scope"] == sc) for sc in SCOPE_SHARE}}
computed["fueleu_scope"] = fueleu_scope
computed["fueleu_scope_rule"] = SCOPE_SHARE

out = ROOT / "truth"
out.mkdir(exist_ok=True)
for name, obj in [("products", products), ("assumptions", assumptions), ("units_sold", units_sold),
                  ("fuel_scenarios", fuel_scenarios), ("suppliers", suppliers), ("claims", claims),
                  ("methodology", methodology), ("vessels", vessels), ("telemetry", telemetry),
                  ("factories", anchors["factories"]), ("voyages", voyages)]:
    (out / f"{name}.yaml").write_text(yaml.safe_dump(obj, sort_keys=False, allow_unicode=True), encoding="utf-8")
(out / "computed_totals.json").write_text(json.dumps(computed, indent=2), encoding="utf-8")

c11 = computed["category_11_tco2e"]
print("Cat11 v3 baseline:", f"{c11['v3_baseline']['total']:,}", "| transition:", f"{c11['v3_transition']['total']:,}")
print("Cat1:", f"{computed['category_1_tco2e']['total']:,}", "| primary coverage %:", computed["category_1_tco2e"]["primary_data_coverage_pct"])
print("Scope 1:", f"{computed['scope_1_2']['scope1_total']:,}", "| Scope 2:", f"{computed['scope_1_2']['scope2_total']:,}")
print("Products:", {k: v["sfoc_g_per_kwh"][75] for k, v in products.items()}, "| PCF suppliers:", [s["id"] for s in suppliers if "pcf" in s])
print("Vessels with telemetry:", [(v["id"], v["product"], v.get("avg_load_2025_pct")) for v in vessels if v["telemetry"]])
print("FuelEU scope:", {k: (v["voyages"], v["in_scope_share_pct"]) for k, v in fueleu_scope.items()})
