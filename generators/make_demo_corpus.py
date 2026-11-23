"""Copy a demonstration subset of corpus/ into corpus_demo/ (about 55 of 137 files).

Every file in the subset belongs to at least one Storyteller project (tenders T1-T4, annual report AR2025,
customer FuelEU story), and each project keeps the planted defects that show its conflicts, calculations and
claims. The full corpus and the eval files are not touched: eval questions are scored against corpus/.

The corpus plants no conflicting value for the Aurora (T2) and BalticGrid (T4) tenders, so the demo copy carries
two extra planted defects (DEMO_DEFECTS below): each edits one copied file and is not in eval/defects.json.

    python generators/make_demo_corpus.py          # rebuilds corpus_demo/ from scratch
"""

from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, DST = ROOT / "corpus", ROOT / "corpus_demo"

SUBSET: dict[str, list[str]] = {
    # used by several projects: methodology, claim register, deliveries (segments and units)
    "shared": [
        "sustainability/methodology_note_cat11_v3.md",
        "sustainability/claim_register.xlsx",
        "sales/deliveries_2025.xlsx",
    ],
    # T1 NordShip (K1, W-32DF, container): rejected claim C02 and the outdated 70 % load in the offer email;
    # NordShip's vessel V11, whose service report contradicts its telemetry; the workshop notes hold the tacit
    # telemetry-coverage fact
    "T1": [
        "sales/tender_request_NordShip.md",
        "sales/tender_answer_NordShip_DRAFT.md",
        "meetings/2025-11-13_tender_kickoff_NordShip.txt",
        "meetings/2025-08-21_assumptions_workshop.txt",
        "rnd/FAT_report_W-32DF.md",
        "rnd/testbed_W-32DF_FAT.csv",
        "sales/email_customer_W-32DF_offer.eml",
        "fleet/telemetry/V11_Saimaa_Runner_2025.csv",
        "fleet/service_reports/V11_service_report_2025.md",
    ],
    # T2 Aurora (K3, W-34DF, cruise): C02 and (demo defect) container running hours in the customer email,
    # archived v2 methodology still marked approved
    "T2": [
        "sales/tender_request_Aurora.md",
        "sales/tender_answer_Aurora_DRAFT.md",
        "meetings/2025-11-27_tender_kickoff_Aurora.txt",
        "rnd/FAT_report_W-34DF.md",
        "rnd/testbed_W-34DF_FAT.csv",
        "sales/email_customer_K3_W-32DF.eml",
        "sustainability/archive/methodology_note_cat11_v2.md",
    ],
    # T3 Kvarken (K4, W-31): test-bench export without fuel and test standard; the outdated 70 % load in the
    # email about the Kvarken Star project; telemetry gap of Kvarken Line's vessel V03
    "T3": [
        "sales/tender_request_Kvarken.md",
        "sales/tender_answer_Kvarken_DRAFT.md",
        "meetings/2025-12-08_tender_kickoff_Kvarken.txt",
        "rnd/FAT_report_W-31.md",
        "rnd/testbed_W-31_FAT.csv",
        "sales/email_customer_K4_W-26.eml",
        "sales/email_customer_K6_W-32DF.eml",
        "fleet/telemetry/V03_Aurora_Spirit_2025.csv",
    ],
    # T4 BalticGrid peaking plant (K2, W-46F): the customer asks for fewer running hours (a what-if); approved
    # claim C04 used in the email; (demo defect) the v2 plant lifetime in the email
    "T4": [
        "sales/email_customer_W-46F_power_plant.eml",
        "rnd/FAT_report_W-46F.md",
        "rnd/testbed_W-46F_FAT.csv",
    ],
    # AR2025: scope 1/2 from three sites; supplier footprints with an email conflict (S01), a questionnaire
    # conflict (S06), a kg/t unit error (S12) and a superseded 2021 EPD (S24)
    "AR2025": [
        "sustainability/FY2025_sustainability_summary.md",
        "sustainability/Q3_2025_sustainability_update.md",
        "sustainability/methodology_note_scope12_operations.md",
        "facilities/energy_F1_Ostrobothnia_Engine_Works_2025.xlsx",
        "facilities/energy_F3_Gdansk_Assembly_2025.xlsx",
        "facilities/energy_F4_Trieste_Service_Centre_2025.xlsx",
        "procurement/vendor_spend_FY2025.xlsx",
        "procurement/EPD_summary_S01.md",
        "procurement/email_S01_footprint.eml",
        "procurement/questionnaires/S01_carbon_questionnaire.xlsx",
        "procurement/EPD_summary_S06.md",
        "procurement/questionnaires/S06_carbon_questionnaire.xlsx",
        "procurement/EPD_summary_S12.md",
        "procurement/questionnaires/S12_carbon_questionnaire.xlsx",
        "procurement/EPD_summary_S24.md",
        "procurement/archive/EPD_summary_S24_2021.md",
        "procurement/questionnaires/S24_carbon_questionnaire.xlsx",
        "meetings/2025-10-15_supplier_data_review.txt",
        "meetings/2025-10-20_claims_review.txt",
    ],
    # FUELEU: voyages and telemetry for V01 and V04; V11 service report against telemetry; V03 telemetry gap
    "FUELEU": [
        "fleet/voyage_reports/V01_Nordic_Tern_voyages_2025.csv",
        "fleet/voyage_reports/V04_Kvarken_Star_voyages_2025.csv",
        "fleet/telemetry/V01_Nordic_Tern_2025.csv",
        "fleet/telemetry/V04_Kvarken_Star_2025.csv",
        "fleet/service_reports/V04_service_report_2025.md",
        "fleet/telemetry/V11_Saimaa_Runner_2025.csv",
        "fleet/service_reports/V11_service_report_2025.md",
        "fleet/telemetry/V03_Aurora_Spirit_2025.csv",
        "meetings/2025-11-26_fleet_data_review.txt",
    ],
}

# file -> (reason, [(old text, new text, expected count)]); applied to the copy in corpus_demo/ only
DEMO_DEFECTS: dict[str, tuple[str, list[tuple[str, str, int]]]] = {
    "sales/email_customer_K3_W-32DF.eml": (
        "conflicting value: cruise running hours copied from a container offer (6000 h/yr; methodology v3: 5500)",
        [("assumptions: 5500 running hours per year", "assumptions: 6000 running hours per year", 1)],
    ),
    "sales/email_customer_W-46F_power_plant.eml": (
        "outdated version: power plant lifetime from methodology v2 (25 yr; methodology v3: 30)",
        [("over a 30 years lifetime", "over a 25 years lifetime", 1),
         ("total plant lifetime of 30 years", "total plant lifetime of 25 years", 1),
         ("for the 30-year period", "for the 25-year period", 1),
         ("and the 30 year", "and the 25 year", 1)],
    ),
}


def apply_demo_defects() -> None:
    for f, (_, edits) in DEMO_DEFECTS.items():
        p = DST / f
        text = p.read_text(encoding="utf-8")
        for old, new, n in edits:
            if text.count(old) != n:
                raise SystemExit(f"{f}: expected {n} x {old!r}, found {text.count(old)}")
            text = text.replace(old, new)
        p.write_text(text, encoding="utf-8")


def main() -> None:
    files = sorted({f for group in SUBSET.values() for f in group})
    missing = [f for f in files if not (SRC / f).is_file()]
    if missing:
        raise SystemExit(f"not in corpus/: {missing}")
    if DST.exists():
        shutil.rmtree(DST)
    for f in files:
        (DST / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SRC / f, DST / f)
    apply_demo_defects()
    print(f"{len(files)} files -> {DST.relative_to(ROOT)} ({len(DEMO_DEFECTS)} demo defects applied)")


if __name__ == "__main__":
    main()
