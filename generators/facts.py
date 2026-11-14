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
    V["telemetry_engines"], V["telemetry_of"] = "14", V["w32df_units_total"]
    return V


if __name__ == "__main__":
    ctx = build_context()
    for k in sorted(ctx):
        print(f"{k} = {ctx[k][:90]!r}")
