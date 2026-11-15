"""Generate the Wartsilli ground-truth dataset (the answer key).

Everything numeric lives here; documents are later rendered FROM this truth.
Every entity draws from its own seeded random generator (R(kind, id)), so adding
products, suppliers or vessels never changes the values of existing ones.
Run:  python generators/gen_truth.py
"""
import json, random
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
A = yaml.safe_load((ROOT / "config/anchors.yaml").read_text(encoding="utf-8"))
P = A["perturbation_pct"] / 100
SCALE = A["scale"]
SEGMENTS = ("container", "cruise", "power_plant")
EF, GWP = A["emission_factors"], A["gwp100_ch4"]


def R(*key):
    """Independent, reproducible random generator per entity."""
    return random.Random(f"{SEED}:" + ":".join(map(str, key)))


def sfoc_at(curve, load_pct):
    pts = sorted((int(k), v) for k, v in curve.items())
    load_pct = min(max(load_pct, pts[0][0]), pts[-1][0])
    for (l0, s0), (l1, s1) in zip(pts, pts[1:]):
        if l0 <= load_pct <= l1:
            return s0 + (s1 - s0) * (load_pct - l0) / (l1 - l0)
    raise ValueError(load_pct)


# ---------- Products ----------
CURVE_SHIFT = 1 + R("curve_shift").uniform(-P, P)        # company-wide shift keeps relative order
products, units_sold, telemetry = {}, {}, {}
for name, a in A["products"].items():
    r = R("product", name)
    products[name] = {
        "rated_mw": round(a["rated_mw"] * (1 + r.uniform(-P, P)), 1),
        "fuels": a["fuels"],
        "sfoc_g_per_kwh": {k: int(round(v * CURVE_SHIFT * (1 + r.uniform(-0.01, 0.01)))) for k, v in a["sfoc_g_per_kwh"].items()},
        "sfoc_conditions": "ISO 3046, MGO / diesel-equivalent, test bed",
    }
    if "methane_slip_g_per_kwh" in a:
        products[name]["methane_slip_g_per_kwh"] = round(a["methane_slip_g_per_kwh"] * (1 + r.uniform(-P, P)), 1)
    units_sold[name] = {s: a["units_sold"].get(s, 0) for s in SEGMENTS}
    telemetry[name] = {"connected": a["telemetry_connected"], "delivered": sum(units_sold[name].values())}
lowest = min(products, key=lambda p: products[p]["sfoc_g_per_kwh"][75])
assert lowest == "W-46F", f"W-46F must stay the most efficient engine (claim C04), got {lowest}"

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
DF = [p for p, v in products.items() if set(v["fuels"]) == {"MGO", "LNG"}]
fuel_scenarios = {"baseline": {p: {"LNG": 0.40, "MGO": 0.60} for p in DF},
                  "transition": {p: {"LNG": 0.70, "MGO": 0.30} for p in DF}}


def mix(pname, scenario):
    fuels = products[pname]["fuels"]
    if fuels == ["LNG"]:
        return {"LNG": 1.0}
    return fuel_scenarios[scenario].get(pname, {"MGO": 1.0})


def engine_lifetime(pname, a, m):
    """Lifetime fuel (t) and tCO2e of one engine for one segment's assumptions."""
    p = products[pname]
    kwh = p["rated_mw"] * 1000 * a["avg_load_pct"] / 100 * a["hours_per_year"] * a["lifetime_years"]
    fuel_t = kwh * sfoc_at(p["sfoc_g_per_kwh"], a["avg_load_pct"]) / 1e6
    co2 = sum(fuel_t * share * EF[f] for f, share in m.items())
    ch4 = kwh * m.get("LNG", 0) * p.get("methane_slip_g_per_kwh", 0) / 1e6 * GWP
    return fuel_t, co2 + ch4


def cat11(version, scenario, units=None):
    units = units or units_sold
    seg = assumptions["versions"][version]["segments"]
    out = {p: round(sum(n * engine_lifetime(p, seg[s], mix(p, scenario))[1] for s, n in segs.items() if n))
           for p, segs in units.items()}
    out["total"] = sum(out.values())
    return out


def per_engine(version, scenario):
    seg = assumptions["versions"][version]["segments"]
    out = {}
    for p in products:
        out[p] = {}
        for s, a in seg.items():
            fuel_t, t = engine_lifetime(p, a, mix(p, scenario))
            out[p][s] = {"lifetime_tco2e": round(t), "lifetime_fuel_t": round(fuel_t), "annual_tco2e": round(t / a["lifetime_years"])}
    return out


# ---------- Quarterly deliveries (year-to-date figures for quarterly updates) ----------
QW = [0.22, 0.25, 0.26, 0.27]
by_quarter = {}
for p, segs in units_sold.items():
    by_quarter[p] = {}
    for s, n in segs.items():
        raw = [n * w for w in QW]
        q = [int(x) for x in raw]
        for i in sorted(range(4), key=lambda i: raw[i] - q[i], reverse=True)[: n - sum(q)]:
            q[i] += 1
        by_quarter[p][s] = q
quarters = {}
for qi, (qn, method, date) in enumerate([("Q1", "v2", "2025-04-15"), ("Q2", "v2", "2025-07-15"), ("Q3", "v3", "2025-11-12"), ("Q4", "v3", "2026-01-20")]):
    ytd = {p: {s: sum(by_quarter[p][s][: qi + 1]) for s in SEGMENTS} for p in products}
    quarters[qn] = {"report_date": date, "method": method, "units_ytd": ytd,
                    "units_ytd_total": sum(sum(v.values()) for v in ytd.values()),
                    "cat11_ytd_baseline": cat11(method, "baseline", ytd)}

# ---------- Customers, fleet sample with telemetry ----------
customers = A["customers"]
cust_by_seg = {s: [c for c in customers if c["segment"] == s] for s in SEGMENTS}
ship_names = ["Nordic Tern", "Baltic Swift", "Aurora Spirit", "Kvarken Star", "Hanse Feeder", "Celtic Breeze",
              "Polar Wren", "Biscay Trader", "Skagen Light", "Oresund Pearl", "Saimaa Runner", "Bothnia Gale",
              "Elbe Carrier", "Archipelago Dawn", "Lofoten Mist", "Aland Voyager", "Weser Express", "Gotland Breeze",
              "Kattegat Spirit", "Riga Courier", "Dogger Bank", "Tallinn Star", "Jutland Trader", "Fjord Princess", "Scheldt Pioneer"]
fleet = [("W-32DF", "container"), ("W-32DF", "cruise"), ("W-26", "container"), ("W-32DF", "container"), ("W-20", "cruise"),
         ("W-46F", "container"), ("W-26", "container"), ("W-32DF", "power_plant"), ("W-34DF", "cruise"), ("W-34DF", "container"),
         ("W-31", "container"), ("W-38", "container"), ("W-50DF", "container"), ("W-14", "cruise"), ("W-34DF", "cruise"),
         ("W-31", "cruise"), ("W-50DF", "container"), ("W-20", "container"), ("W-26", "cruise"), ("W-38", "cruise"),
         ("W-46F", "container"), ("W-32DF", "cruise"), ("W-34DF", "container"), ("W-14", "cruise"), ("W-31", "container")]
v3 = assumptions["versions"]["v3"]["segments"]
vessels, seg_count = [], {s: 0 for s in SEGMENTS}
for i in range(SCALE["vessels"]):
    pname, seg = fleet[i % len(fleet)]
    vid = f"V{i+1:02d}"
    cust = cust_by_seg[seg][seg_count[seg] % len(cust_by_seg[seg])]; seg_count[seg] += 1
    r = R("vessel", vid)
    v = {"id": vid, "name": ship_names[i], "product": pname, "segment": seg, "customer": cust["id"],
         "engines": 2 if seg != "power_plant" else 3, "delivered": f"20{18 + i % 7}", "telemetry": i < SCALE["vessels_with_telemetry"]}
    if v["telemetry"]:
        months = []
        for m in range(1, 13):
            hrs = round(v3[seg]["hours_per_year"] / 12 * r.uniform(0.8, 1.15))
            load = round(v3[seg]["avg_load_pct"] * r.uniform(0.9, 1.08), 1)
            kwh = v["engines"] * products[pname]["rated_mw"] * 1000 * load / 100 * hrs
            fuel = kwh * sfoc_at(products[pname]["sfoc_g_per_kwh"], load) / 1e6
            fuels = products[pname]["fuels"]
            lng = 1.0 if fuels == ["LNG"] else (r.uniform(0.3, 0.55) if "LNG" in fuels else 0)
            months.append({"month": f"2025-{m:02d}", "running_hours": hrs, "avg_load_pct": load,
                           "fuel_mgo_t": round(fuel * (1 - lng), 1), "fuel_lng_t": round(fuel * lng, 1)})
        v["monthly"] = months
        v["avg_load_2025_pct"] = round(sum(x["avg_load_pct"] * x["running_hours"] for x in months) / sum(x["running_hours"] for x in months), 1)
        v["running_hours_2025"] = sum(x["running_hours"] for x in months)
    vessels.append(v)

# ---------- Service visits ----------
tel_vessels = [v for v in vessels if v["telemetry"]]
findings_pool = ["turbocharger cleaning", "fuel injector replacement on two cylinders", "fuel pump calibration",
                 "charge air cooler inspection", "lube oil analysis within limits", "exhaust valve overhaul",
                 "gas valve unit inspection", "crankcase inspection without remarks"]
service_visits = []
for v in R("service").sample(tel_vessels, min(SCALE["service_reports"], len(tel_vessels))):
    r = R("service", v["id"])
    service_visits.append({"vessel": v["id"], "date": f"2025-{r.randint(10, 12):02d}-{r.randint(1, 28):02d}",
                           "engine_hours_counter": r.randrange(18000, 62000, 10), "avg_load_2025_pct": v["avg_load_2025_pct"],
                           "running_hours_2025": v["running_hours_2025"], "findings": r.sample(findings_pool, 2)})
service_visits.sort(key=lambda x: x["vessel"])

# ---------- Group 2: suppliers ----------
categories = [("castings", "mass", 2.0), ("steel", "mass", 2.0), ("turbochargers", "mass", 6.5),
              ("electronics", "spend", 0.35), ("fuel_injection", "mass", 5.0), ("crankshafts", "mass", 2.4),
              ("piping", "mass", 2.2), ("automation_software", "spend", 0.12), ("bearings", "mass", 3.1),
              ("gaskets_seals", "mass", 4.2), ("logistics_services", "spend", 0.28), ("forgings", "mass", 2.6)]
first = ["Tomas", "Annika", "Pekka", "Sofia", "Jari", "Helena", "Mats", "Katja", "Ville", "Riikka", "Olli", "Elina"]
last = ["Lindqvist", "Koivisto", "Nyberg", "Salonen", "Holm", "Lehtonen", "Berg", "Aalto", "Sjoberg", "Heikkila"]


def letters(i):
    s = ""
    i += 1
    while i:
        i, rem = divmod(i - 1, 26)
        s = chr(65 + rem) + s
    return s


suppliers = []
for i in range(SCALE["suppliers"]):
    sid = f"S{i+1:02d}"
    r = R("supplier", sid)
    cat, basis, generic = categories[i % len(categories)]
    s = {"id": sid, "name": f"Supplier {letters(i)} Oy", "category": cat, "spend_eur": r.randrange(1_000_000, 20_000_000, 50_000),
         "basis": basis, "generic_factor": generic, "generic_factor_unit": "tCO2e/t" if basis == "mass" else "kgCO2e/EUR",
         "contact": f"{r.choice(first)} {r.choice(last)}, Key Account Manager"}
    if basis == "mass":
        s["mass_t"] = r.randrange(200, 6000, 10)
        if r.random() < SCALE["supplier_pcf_share"]:
            s["pcf"] = {"value": round(generic * r.uniform(0.5, 0.85), 2), "unit": s["generic_factor_unit"],
                        "document": "EPD", "valid_until": r.choice(["2026-12-31", "2027-12-31", "2028-06-30"])}
    suppliers.append(s)


def cat1():
    rows, total, primary = [], 0.0, 0
    for s in suppliers:
        f = s["pcf"]["value"] if "pcf" in s else s["generic_factor"]
        e = s["mass_t"] * f if s["basis"] == "mass" else s["spend_eur"] * f / 1000
        rows.append({"id": s["id"], "tco2e": round(e), "data_type": "primary" if "pcf" in s else "secondary"})
        total += e
        primary += s["spend_eur"] if "pcf" in s else 0
    return {"by_supplier": rows, "total": round(total),
            "primary_data_coverage_pct": round(100 * primary / sum(s["spend_eur"] for s in suppliers), 1)}


# ---------- Own operations (Scope 1 and 2) ----------
def scope12():
    out, s1, s2 = [], 0.0, 0.0
    for f in A["factories"]:
        gas = f["natural_gas_mwh"] * A["natural_gas_tco2_per_mwh"]
        tb = f["testbed_fuel_t"] * EF["MGO"]
        el = f["electricity_mwh"] * (1 - f["renewable_share"]) * A["grid_tco2_per_mwh"][f["country"]]
        out.append({"id": f["id"], "scope1_tco2e": round(gas + tb), "scope2_location_tco2e": round(el)})
        s1 += gas + tb; s2 += el
    return {"by_factory": out, "scope1_total": round(s1), "scope2_total": round(s2)}


# ---------- Group 3: claims & methodology ----------
p32, p26, p46 = products["W-32DF"], products["W-26"], products["W-46F"]
claims = [
    {"id": "C01", "status": "approved", "approved_by": "Head of Sustainability", "date": "2025-10-14",
     "text": f"At 75% load, W-32DF uses {100 * (1 - p32['sfoc_g_per_kwh'][75] / p26['sfoc_g_per_kwh'][75]):.1f}% less fuel per kWh than W-26.",
     "basis": "Test-bed SFOC, ISO 3046, MGO", "type": "product comparison"},
    {"id": "C02", "status": "rejected", "date": "2025-10-20", "text": "W-32DF is a zero-emission ready engine.",
     "reason": "No zero-carbon fuel validated; capability claim without reduction evidence."},
    {"id": "C03", "status": "pending", "date": "2025-11-03", "text": "Switching to LNG cuts lifecycle GHG emissions by 20%.",
     "reason": "Methane slip not yet included in calculation."},
    {"id": "C04", "status": "approved", "approved_by": "Head of Sustainability", "date": "2025-10-14",
     "text": f"W-46F has the lowest specific fuel consumption in the Wartsilli portfolio: {p46['sfoc_g_per_kwh'][75]} g/kWh at 75% load.",
     "basis": "Test-bed SFOC, ISO 3046, MGO", "type": "product claim"},
]
methodology = {"category_11": {"current": "v3", "boundary": "direct use-phase, tank-to-wake + methane slip",
                               "gwp_source": "IPCC AR6", "assumptions_ref": "assumptions.yaml"}}

# ---------- Customer voyage reports ----------
VR = A["voyage_reports"]
SCOPE_SHARE = {"intra-EU": 1.0, "EU-to-non-EU": 0.5, "non-EU-to-EU": 0.5, "non-EU": 0.0}
cust_name = {c["id"]: c["name"] for c in customers}
vr_vessels = [v for v in tel_vessels if v["product"] in DF and v["segment"] != "power_plant"][: SCALE["voyage_report_vessels"]]
voyages, fueleu_scope = [], {}
for v in vr_vessels:
    r = R("voyages", v["id"])
    port, rows, n = r.choice(VR["eu_ports"]), [], 0
    for mo in v["monthly"]:
        k = r.randint(2, 4)
        w = [r.uniform(0.6, 1.4) for _ in range(k)]
        mgo_left, lng_left = mo["fuel_mgo_t"], mo["fuel_lng_t"]
        for i in range(k):
            nxt = r.choice(VR["non_eu_ports"]) if r.random() < 0.22 else r.choice(VR["eu_ports"])
            if nxt == port:
                nxt = r.choice([p_ for p_ in VR["eu_ports"] if p_ != port])
            eu_from, eu_to = port in VR["eu_ports"], nxt in VR["eu_ports"]
            scope = "intra-EU" if eu_from and eu_to else "EU-to-non-EU" if eu_from else "non-EU-to-EU" if eu_to else "non-EU"
            if i < k - 1:
                mgo = round(mo["fuel_mgo_t"] * w[i] / sum(w), 1); lng = round(mo["fuel_lng_t"] * w[i] / sum(w), 1)
                mgo_left = round(mgo_left - mgo, 1); lng_left = round(lng_left - lng, 1)
            else:
                mgo, lng = mgo_left, lng_left
            n += 1
            rows.append({"voyage": f"{v['id']}-{n:03d}", "departure": f"{mo['month']}-{min(28, 1 + i * (28 // k) + r.randint(0, 3)):02d}",
                         "from_port": port, "to_port": nxt, "eu_scope": scope, "fuel_mgo_t": mgo, "fuel_lng_t": lng})
            port = nxt
    voyages.append({"vessel": v["id"], "name": v["name"], "owner": cust_name[v["customer"]], "voyages": rows})
    tm = sum(x["fuel_mgo_t"] for x in rows); tl = sum(x["fuel_lng_t"] for x in rows)
    im = sum(x["fuel_mgo_t"] * SCOPE_SHARE[x["eu_scope"]] for x in rows); il = sum(x["fuel_lng_t"] * SCOPE_SHARE[x["eu_scope"]] for x in rows)
    fueleu_scope[v["id"]] = {"voyages": len(rows), "fuel_mgo_t": round(tm, 1), "fuel_lng_t": round(tl, 1),
                             "in_scope_mgo_t": round(im, 1), "in_scope_lng_t": round(il, 1),
                             "in_scope_share_pct": round(100 * (im + il) / (tm + tl), 1),
                             "by_scope": {sc: sum(1 for x in rows if x["eu_scope"] == sc) for sc in SCOPE_SHARE}}

computed = {
    "category_11_tco2e": {f"{v}_{sc}": cat11(v, sc) for v in ("v2", "v3") for sc in fuel_scenarios},
    "category_1_tco2e": cat1(),
    "per_engine": {f"{v}_{sc}": per_engine(v, sc) for v in ("v2", "v3") for sc in fuel_scenarios},
    "scope_1_2": scope12(),
    "quarters": quarters,
    "fueleu_scope": fueleu_scope,
    "fueleu_scope_rule": SCOPE_SHARE,
}

out = ROOT / "truth"
out.mkdir(exist_ok=True)
for name, obj in [("products", products), ("assumptions", assumptions), ("units_sold", units_sold), ("fuel_scenarios", fuel_scenarios),
                  ("suppliers", suppliers), ("claims", claims), ("methodology", methodology), ("vessels", vessels),
                  ("telemetry", telemetry), ("factories", A["factories"]), ("voyages", voyages), ("customers", customers),
                  ("tenders", A["tenders"]), ("service_visits", service_visits), ("units_by_quarter", by_quarter)]:
    (out / f"{name}.yaml").write_text(yaml.safe_dump(obj, sort_keys=False, allow_unicode=True), encoding="utf-8")
(out / "computed_totals.json").write_text(json.dumps(computed, indent=2), encoding="utf-8")

c11 = computed["category_11_tco2e"]
print("Cat11 v3 baseline:", f"{c11['v3_baseline']['total']:,}", "| v2:", f"{c11['v2_baseline']['total']:,}", "| transition:", f"{c11['v3_transition']['total']:,}")
print("Cat1:", f"{computed['category_1_tco2e']['total']:,}", "| coverage %:", computed["category_1_tco2e"]["primary_data_coverage_pct"],
      "| PCF suppliers:", sum("pcf" in s for s in suppliers), "of", len(suppliers))
print("Scope 1:", f"{computed['scope_1_2']['scope1_total']:,}", "| Scope 2:", f"{computed['scope_1_2']['scope2_total']:,}")
print("SFOC@75:", {k: v["sfoc_g_per_kwh"][75] for k, v in products.items()})
print("Vessels:", len(vessels), "telemetry:", len(tel_vessels), "| voyage reports:", list(fueleu_scope), "| service:", [s["vessel"] for s in service_visits])
print("Quarters YTD units:", {q: v["units_ytd_total"] for q, v in quarters.items()})
