"""Build the variable context used by jobs/*.yaml and prompts.

Every value is a display-ready string. Jobs reference them as ${name}.
Add new variables here; never put numbers directly into prompts or jobs.
"""
import json
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
SEG_LABEL = {"container": "container vessels", "cruise": "cruise ships", "power_plant": "power plants"}


def _t(name):
    return yaml.safe_load((ROOT / f"truth/{name}.yaml").read_text(encoding="utf-8"))


def n(x):
    """Thousands separator, e.g. 19840447 -> '19,840,447'."""
    return f"{x:,}"


def build_context():
    prod, asm, units, sup = _t("products"), _t("assumptions"), _t("units_sold"), _t("suppliers")
    claims, scen = _t("claims"), _t("fuel_scenarios")
    tot = json.loads((ROOT / "truth/computed_totals.json").read_text(encoding="utf-8"))
    anchors = yaml.safe_load((ROOT / "config/anchors.yaml").read_text(encoding="utf-8"))
    people = yaml.safe_load((ROOT / "config/people.yaml").read_text(encoding="utf-8"))
    V = {}

    # company & people
    V["company"] = anchors["company"]
    V["year"] = str(anchors["reporting_year"])
    for key, p in people.items():
        V[f"{key}"] = f"{p['name']}, {p['title']}"
        V[f"{key}_name"] = p["name"]
        V[f"{key}_first"] = p["name"].split()[0]

    # products
    for pname, p in prod.items():
        k = pname.replace("-", "").lower()          # W-32DF -> w32df
        V[f"{k}"] = pname
        V[f"{k}_mw"] = f"{p['rated_mw']}"
        V[f"{k}_fuels"] = " and ".join(p["fuels"])
        V[f"{k}_sfoc_conditions"] = p["sfoc_conditions"]
        for load, val in p["sfoc_g_per_kwh"].items():
            V[f"{k}_sfoc_{load}"] = str(val)
        V[f"{k}_sfoc_table"] = "\n".join(f"  - {l}% load: {v} g/kWh" for l, v in p["sfoc_g_per_kwh"].items())
        if "methane_slip_g_per_kwh" in p:
            V[f"{k}_slip"] = str(p["methane_slip_g_per_kwh"])
        V[f"{k}_units_total"] = str(sum(units[pname].values()))
        for seg, cnt in units[pname].items():
            V[f"{k}_units_{seg}"] = str(cnt)
    V["units_total"] = str(sum(sum(s.values()) for s in units.values()))
    a26, a32 = prod["W-26"]["sfoc_g_per_kwh"][75], prod["W-32DF"]["sfoc_g_per_kwh"][75]
    V["sfoc_diff_75_pct"] = f"{100 * (a26 - a32) / a26:.1f}"

    # assumptions
    for ver in ("v2", "v3"):
        vv = asm["versions"][ver]
        V[f"{ver}_approved"] = vv["approved"]
        rows = []
        for seg, a in vv["segments"].items():
            for f in ("hours_per_year", "avg_load_pct", "lifetime_years"):
                V[f"{ver}_{seg}_{f.split('_')[0] if f != 'avg_load_pct' else 'load'}"] = str(a[f])
            rows.append(f"  - {SEG_LABEL[seg]}: {a['hours_per_year']} running hours per year, "
                        f"{a['avg_load_pct']}% average load, {a['lifetime_years']} years lifetime")
        V[f"{ver}_assumption_table"] = "\n".join(rows)
    V["v3_change_reason"] = asm["versions"]["v3"]["change_reason"]
    V["ef_mgo"], V["ef_lng"] = str(anchors["emission_factors"]["MGO"]), str(anchors["emission_factors"]["LNG"])
    V["gwp_ch4"] = str(anchors["gwp100_ch4"])
    V["lng_share_baseline"] = f"{int(scen['baseline']['W-32DF']['LNG'] * 100)}%"
    V["lng_share_transition"] = f"{int(scen['transition']['W-32DF']['LNG'] * 100)}%"

    # computed totals
    c11 = tot["category_11_tco2e"]
    for key, d in c11.items():                       # e.g. v3_baseline
        V[f"cat11_{key}_total"] = n(d["total"])
        for pname in prod:
            V[f"cat11_{key}_{pname.replace('-', '').lower()}"] = n(d[pname])
    V["cat11_v3_base_mt"] = f"{c11['v3_baseline']['total'] / 1e6:.1f}"
    chg = 100 * (c11["v3_baseline"]["total"] - c11["v2_baseline"]["total"]) / c11["v2_baseline"]["total"]
    V["cat11_v2_to_v3_pct"] = f"{chg:+.1f}"
    tr = 100 * (c11["v3_transition"]["total"] - c11["v3_baseline"]["total"]) / c11["v3_baseline"]["total"]
    V["cat11_transition_vs_base_pct"] = f"{tr:+.1f}"
    for key, d in tot["per_engine"].items():
        for pname, segs in d.items():
            for seg, vals in segs.items():
                base = f"pe_{key}_{pname.replace('-', '').lower()}_{seg}"
                V[f"{base}_life"] = n(vals["lifetime_tco2e"])
                V[f"{base}_annual"] = n(vals["annual_tco2e"])
                V[f"{base}_fuel"] = n(vals["lifetime_fuel_t"])
    c1 = tot["category_1_tco2e"]
    V["cat1_total"], V["cat1_coverage"] = n(c1["total"]), str(c1["primary_data_coverage_pct"])
    V["supplier_count"] = str(len(sup))
    V["supplier_table"] = "\n".join(
        f"  - {s['id']} {s['name']} ({s['category']}): spend EUR {n(s['spend_eur'])}"
        + (f", {n(s['mass_t'])} t" if "mass_t" in s else "")
        + (f", supplier EPD {s['pcf']['value']} {s['pcf']['unit']}" if "pcf" in s else ", no supplier data (generic factor)")
        for s in sup)

    # the supplier with a PCF used in the conflict scenario
    sp = next(s for s in sup if "pcf" in s)
    V.update({"sp_id": sp["id"], "sp_name": sp["name"], "sp_category": sp["category"],
              "sp_pcf": str(sp["pcf"]["value"]), "sp_pcf_wrong": str(round(sp["pcf"]["value"] * 1.18, 2)),
              "sp_unit": sp["pcf"]["unit"], "sp_valid": sp["pcf"]["valid_until"],
              "sp_mass": n(sp.get("mass_t", 0)), "sp_spend": n(sp["spend_eur"]),
              "sp_a1": str(round(sp["pcf"]["value"] * 0.78, 2)), "sp_a2": str(round(sp["pcf"]["value"] * 0.06, 2)),
              "sp_a3": str(round(sp["pcf"]["value"] - round(sp["pcf"]["value"] * 0.78, 2) - round(sp["pcf"]["value"] * 0.06, 2), 2))})

    # claims
    for c in claims:
        V[f"claim_{c['id'].lower()}_text"] = c["text"]
        V[f"claim_{c['id'].lower()}_status"] = c["status"]
        if "reason" in c:
            V[f"claim_{c['id'].lower()}_reason"] = c["reason"]

    # fleet / telemetry (tacit fact: only used in meeting notes)
    tel = _t("telemetry")
    V["telemetry_engines"] = str(tel["W-32DF"]["connected"])
    V["telemetry_of"] = str(tel["W-32DF"]["delivered"])
    V["telemetry_all_connected"] = str(sum(t["connected"] for t in tel.values()))
    V["telemetry_all_delivered"] = str(sum(t["delivered"] for t in tel.values()))

    # own operations
    s12 = tot["scope_1_2"]
    V["scope1_total"], V["scope2_total"] = n(s12["scope1_total"]), n(s12["scope2_total"])
    V["factory_table"] = "\n".join(
        f"  - {f['name']} ({f['country']}): electricity {n(f['electricity_mwh'])} MWh, {int(f['renewable_share'] * 100)}% renewable, "
        f"natural gas {n(f['natural_gas_mwh'])} MWh, test-bed fuel {n(f['testbed_fuel_t'])} t"
        for f in _t("factories"))
    anc = yaml.safe_load((ROOT / "config/anchors.yaml").read_text(encoding="utf-8"))
    V["ef_gas_mwh"] = str(anc["natural_gas_tco2_per_mwh"])
    for c, g in anc["grid_tco2_per_mwh"].items():
        V[f"grid_{c.lower()}"] = str(g)
    fac = {f["id"]: f for f in _t("factories")}
    for row in s12["by_factory"]:
        f = fac[row["id"]]; k = row["id"].lower()
        V[f"{k}_name"], V[f"{k}_country"] = f["name"], f["country"]
        V[f"{k}_s1"], V[f"{k}_s2"] = n(row["scope1_tco2e"]), n(row["scope2_location_tco2e"])
        V[f"{k}_elec"], V[f"{k}_ren"] = n(f["electricity_mwh"]), str(int(round(f["renewable_share"] * 100)))
        V[f"{k}_gas"], V[f"{k}_testfuel"] = n(f["natural_gas_mwh"]), n(f["testbed_fuel_t"])
        V[f"{k}_s1_gas"] = n(round(f["natural_gas_mwh"] * anc["natural_gas_tco2_per_mwh"]))
        V[f"{k}_s1_test"] = n(round(f["testbed_fuel_t"] * anc["emission_factors"]["MGO"]))
        V[f"{k}_elec_fossil"] = n(round(f["electricity_mwh"] * (1 - f["renewable_share"])))
    for vid, fs in tot.get("fueleu_scope", {}).items():
        k = vid.lower()
        V[f"{k}_fueleu_share"] = str(fs["in_scope_share_pct"])
        V[f"{k}_voyages"] = str(fs["voyages"])
    V["product_list"] = ", ".join(f"{k} ({v['rated_mw']} MW)" for k, v in prod.items())

    # portfolio-wide summaries (so jobs never hard-code the product list)
    V["units_by_product"] = ", ".join(f"{p_} {sum(units[p_].values())}" for p_ in prod)
    for key in ("v2_baseline", "v3_baseline", "v3_transition"):
        V[f"cat11_{key}_by_product"] = ", ".join(f"{p_} {n(c11[key][p_])}" for p_ in prod)
    V["telemetry_by_product"] = ", ".join(f"{p_} {t['connected']} of {t['delivered']}" for p_, t in tel.items())
    V["epd_count"] = str(sum("pcf" in x for x in sup))
    V["factory_count"] = str(len(fac))
    V["factory_results"] = "; ".join(f"{fac[r['id']]['name']} Scope 1 {n(r['scope1_tco2e'])}, Scope 2 {n(r['scope2_location_tco2e'])}"
                                     for r in s12["by_factory"])
    V["grid_factors"] = ", ".join(f"{c} {g} tCO2/MWh" for c, g in anc["grid_tco2_per_mwh"].items())
    for qn, q in tot["quarters"].items():
        k = qn.lower()
        V[f"{k}_date"], V[f"{k}_method"] = q["report_date"], q["method"]
        V[f"{k}_units"], V[f"{k}_cat11"] = str(q["units_ytd_total"]), n(q["cat11_ytd_baseline"]["total"])
        V[f"{k}_units_by_product"] = ", ".join(f"{p_} {sum(v.values())}" for p_, v in q["units_ytd"].items() if sum(v.values()))
    for c in _t("customers"):
        k = c["id"].lower()
        V[f"{k}_name"], V[f"{k}_contact"] = c["name"], f"{c['contact']}, {c['name']}"
    return V


def build_entities():
    """Lists of per-item variables for job templates (jobs/templates.yaml, `foreach`).
    Each item is a dict of display strings; templates reference them as ${item_...}."""
    prod, sup, ves, fac = _t("products"), _t("suppliers"), _t("vessels"), _t("factories")
    units = _t("units_sold")
    tot = json.loads((ROOT / "truth/computed_totals.json").read_text(encoding="utf-8"))
    ent = {"products": [], "suppliers_pcf": [], "vessels_telemetry": [], "factories": []}
    for name, p in prod.items():
        pe = tot["per_engine"]["v3_baseline"][name]
        ent["products"].append({
            "item": name, "item_key": name.replace("-", "").lower(), "item_mw": str(p["rated_mw"]),
            "item_fuels": " and ".join(p["fuels"]), "item_conditions": p["sfoc_conditions"],
            "item_sfoc_table": "\n".join(f"  - {l}% load: {v} g/kWh" for l, v in p["sfoc_g_per_kwh"].items()),
            "item_sfoc_75": str(p["sfoc_g_per_kwh"][75]), "item_sfoc_25": str(p["sfoc_g_per_kwh"][25]),
            "item_units": str(sum(units[name].values())),
            "item_slip": f"{p['methane_slip_g_per_kwh']} g CH4/kWh in gas mode" if "methane_slip_g_per_kwh" in p else "not applicable (diesel only)",
            "item_life_container": n(pe["container"]["lifetime_tco2e"])})
    for s in sup:
        if "pcf" not in s:
            continue
        v = s["pcf"]["value"]
        a1, a2 = round(v * 0.78, 2), round(v * 0.06, 2)
        ent["suppliers_pcf"].append({
            "item_id": s["id"], "item_name": s["name"], "item_category": s["category"].replace("_", " "),
            "item_pcf": str(v), "item_unit": s["pcf"]["unit"], "item_valid": s["pcf"]["valid_until"],
            "item_mass": n(s.get("mass_t", 0)), "item_spend": n(s["spend_eur"]),
            "item_a1": str(a1), "item_a2": str(a2), "item_a3": str(round(v - a1 - a2, 2))})
    for v in ves:
        if v["telemetry"]:
            ent["vessels_telemetry"].append({"item_id": v["id"], "item_name": v["name"], "item_product": v["product"],
                                             "item_segment": v["segment"].replace("_", " "), "item_engines": str(v["engines"]),
                                             "item_load": str(v["avg_load_2025_pct"])})
    for f in fac:
        ent["factories"].append({"item_id": f["id"], "item_name": f["name"], "item_country": f["country"]})

    # all suppliers (for email threads); EPD suppliers also carry their contact
    for x in ent["suppliers_pcf"]:
        x["item_contact"] = next(s["contact"] for s in sup if s["id"] == x["item_id"])
    ent["suppliers_all"] = [{"item_id": s["id"], "item_name": s["name"], "item_category": s["category"].replace("_", " "),
                             "item_contact": s["contact"], "item_spend": n(s["spend_eur"]), "item_mass": n(s.get("mass_t", 0)),
                             "item_basis": s["basis"], "item_has_pcf": "pcf" in s,
                             "item_pcf": str(s["pcf"]["value"]) if "pcf" in s else "", "item_unit": s["generic_factor_unit"],
                             "item_valid": s["pcf"]["valid_until"] if "pcf" in s else ""} for s in sup]

    # customers with their first vessel (product, segment) and the matching per-engine figures
    asm = _t("assumptions")["versions"]
    cust = _t("customers")
    seg_label = {"container": "container vessels", "cruise": "cruise ships", "power_plant": "power plants"}
    def engine_facts(prod_name, seg, version="v3"):
        pe = tot["per_engine"][f"{version}_baseline"][prod_name][seg]
        a = asm[version]["segments"][seg]
        p_ = prod[prod_name]
        return {"item_product": prod_name, "item_segment": seg, "item_segment_label": seg_label[seg],
                "item_mw": str(p_["rated_mw"]), "item_fuels": " and ".join(p_["fuels"]),
                "item_sfoc_table": "\n".join(f"  - {l}% load: {v} g/kWh" for l, v in p_["sfoc_g_per_kwh"].items()),
                "item_sfoc_75": str(p_["sfoc_g_per_kwh"][75]), "item_conditions": p_["sfoc_conditions"],
                "item_hours": str(a["hours_per_year"]), "item_load": str(a["avg_load_pct"]), "item_lifetime": str(a["lifetime_years"]),
                "item_life": n(pe["lifetime_tco2e"]), "item_annual": n(pe["annual_tco2e"]), "item_fuel_life": n(pe["lifetime_fuel_t"]),
                "item_slip": f"{p_['methane_slip_g_per_kwh']} g CH4/kWh" if "methane_slip_g_per_kwh" in p_ else "not applicable"}
    ent["customers"] = []
    for c in cust:
        v = next((x for x in ves if x["customer"] == c["id"]), None)
        if not v:
            continue
        ent["customers"].append({"item_id": c["id"], "item_name": c["name"], "item_contact": f"{c['contact']}, {c['name']}",
                                 "item_country": c["country"], "item_vessel": v["name"], "item_vessel_id": v["id"],
                                 "item_engines": str(v["engines"]), **engine_facts(v["product"], v["segment"])})
    req_dates = {"T1": "2025-11-10", "T2": "2025-11-24", "T3": "2025-12-03"}
    kick_dates = {"T1": "2025-11-13", "T2": "2025-11-27", "T3": "2025-12-08"}
    ent["tenders"] = []
    for t in _t("tenders"):
        c = next(x for x in cust if x["id"] == t["customer"])
        ent["tenders"].append({"item_id": t["id"], "item_slug": "".join(ch for ch in c["name"].split()[0] if ch.isalnum()), "item_customer": c["name"], "item_contact": f"{c['contact']}, {c['name']}",
                               "item_country": c["country"], "item_vessel_type": t["vessel_type"], "item_deadline": t["deadline"],
                               "item_engine_count": str(t["engines"]), "item_request_date": req_dates[t["id"]],
                               "item_kickoff_date": kick_dates[t["id"]], **engine_facts(t["product"], t["segment"])})
    ent["tenders_templated"] = [t for t in ent["tenders"] if t["item_id"] != "T1"]

    # service visits
    ent["service_visits"] = []
    for sv in _t("service_visits"):
        v = next(x for x in ves if x["id"] == sv["vessel"])
        c = next(x for x in cust if x["id"] == v["customer"])
        ent["service_visits"].append({"item_id": v["id"], "item_name": v["name"], "item_owner": c["name"], "item_product": v["product"],
                                      "item_engines": str(v["engines"]), "item_date": sv["date"], "item_counter": n(sv["engine_hours_counter"]),
                                      "item_hours_2025": n(sv["running_hours_2025"]), "item_load_stated": str(sv["avg_load_2025_pct"]),
                                      "item_findings": "; ".join(sv["findings"])})

    # quarterly updates written from templates (Q1, Q2; Q3 and the full-year summary are hand-written jobs)
    ent["quarters_early"] = []
    for qn in ("Q1", "Q2"):
        q = tot["quarters"][qn]
        ent["quarters_early"].append({"item": qn, "item_date": q["report_date"], "item_method": q["method"],
                                      "item_units": str(q["units_ytd_total"]), "item_cat11": n(q["cat11_ytd_baseline"]["total"]),
                                      "item_units_by_product": ", ".join(f"{p_} {sum(v.values())}" for p_, v in q["units_ytd"].items() if sum(v.values()))})
    return ent


if __name__ == "__main__":
    ctx = build_context()
    for k in sorted(ctx):
        print(f"{k} = {ctx[k][:90]!r}")
