# Methodology note: Scope 3 Category 11 - use of sold products (v3)

Author: Anna Virtanen, Sustainability Analyst  
Date: 2025-09-30  

## Document control

**Document Owner:** Anna Virtanen, Sustainability Analyst
**Approver:** Heidi Nieminen, Head of Sustainability
**Version:** v3
**Approval Date:** 2025-09-30
**Status:** Approved for reporting year 2025

This controlled methodology note defines the calculation approach for Scope 3 Category 11 emissions at Wartsilli Oyj. It supersedes the previous version (v2) approved on 2024-03-15. The document outlines the direct use-phase boundaries, covering tank-to-wake CO2 and methane slip for the W-26 and W-32DF engine segments sold in 2025. Indirect use-phase emissions are explicitly excluded from this scope.

| Field | Detail |
| :--- | :--- |
| **Document ID** | MET-METH-SO3-11-v3 |
| **Distribution List** | Sustainability Team, CFO Office, External Auditors |
| **Review Cycle** | Annual update based on fleet telemetry and service contract data |

Refer to the "Changes from the previous version" section for a detailed comparison between v2 and v3 assumptions regarding running hours, load factors, and lifetime estimates.

## Purpose and scope


This methodology note establishes the calculation framework for Wartsilli Oyj's Scope 3 Category 11 emissions corresponding to reporting year 2025. Reporting this category is essential for providing transparency regarding the carbon footprint of our products throughout their operational life, enabling customers to assess their own emission profiles and supporting our commitment to decarbonisation targets under the GHG Protocol.

The scope is strictly limited to direct use-phase emissions arising from the combustion of fuel in engines sold by Wartsilli Oyj. This encompasses tank-to-wake CO2 emissions and methane slip specifically for gas-mode operation on dual-fuel units. Indirect use-phase emissions, such as those from upstream electricity generation or refrigeration during storage, are excluded from this calculation.

The analysis covers the following specific product models and their respective markets:
*   **W-26**: A 3.8 MW engine designed exclusively for marine container and cruise applications, operating on Marine Gas Oil (MGO).
*   **W-32DF**: A 9.3 MW dual-fuel engine capable of running on MGO or Liquefied Natural Gas (LNG), serving container ships, cruise liners, and land-based power plants.

The calculation encompasses a total of 54 engines delivered during the reporting year: 24 units of the W-26 (18 for container vessels, 6 for cruise ships) and 30 units of the W-32DF (10 for container vessels, 8 for cruise ships, and 12 for power plants). This document serves as a controlled reference for internal sustainability analysts, external auditors, and customers requiring validated emission data for 2025 compliance.

## Reporting boundary and calculation method


The reporting boundary for Scope 3 Category 11 encompasses direct use-phase greenhouse gas emissions associated with the combustion of fuels in Wartsilli Oyj products after delivery to customers. This scope explicitly includes tank-to-wake CO2 and methane slip where applicable for gas operation. Indirect use-phase emissions, such as those from electricity generation or auxiliary power on board that are not directly linked to the engine's rated output capacity in the calculation model, are excluded from this methodology. The boundary covers all units sold and delivered during the reporting year 2025, projected over their respective economic lifetimes.

The calculation logic aggregates emissions based on specific product segments: the W-26 marine engine (3.8 MW, MGO fuel) and the W-32DF power plant (9.3 MW, dual-fuel capable). The total emissions are derived by multiplying the number of units delivered by the rated power output, average operational load factor, annual operating hours, product lifetime in years, specific fuel consumption rate, and the relevant emission factors. For the W-32DF, additional methane slip is calculated separately for gas operation modes. The governing formula for the calculation is expressed as follows:

$$ \text{Total CO}_2\text{e} = \sum (\text{Units}_{i} \times P_{\text{rated}, i} \times \text{Load}_{i} \times H_{\text{annual}, i} \times L_{\text{life}, i} \times SFC_{i} \times EF_{\text{fuel}}) + (\text{Methane Slip}_{\text{LNG}}) $$

Where:
*   $\text{Units}_{i}$ represents the quantity of engines delivered in 2025 (W-26: 24 units; W-32DF: 30 units).
*   $P_{\text{rated}, i}$ is the rated power in MW.
*   $\text{Load}_{i}$ and $H_{\text{annual}, i}$ define the average load factor and annual running hours per year, varying by vessel type (container, cruise) or application (power plant).
*   $L_{\text{life}, i}$ denotes the projected lifetime in years (25 years for vessels, 30 years for power plants).
*   $SFC_{i}$ is the specific fuel consumption taken from test-bed curves complying with ISO 3046 standards.
*   $EF_{\text{fuel}}$ refers to emission factors of 3.206 tCO2/t fuel for MGO and 2.75 tCO2/t fuel for LNG.
*   Methane slip is calculated at 3.1 g CH4/kWh for the W-32DF in gas mode, utilizing a Global Warming Potential (GWP100) of 29.8.

Fuel scenarios for the W-32DF account for a baseline transition of 40% LNG usage over the lifetime and a potential future transition to 70% LNG. This structured approach ensures consistent and auditable estimation of carbon footprints across the product portfolio.

## Use-phase assumptions by segment

The following table outlines the key operational parameters and lifetime assumptions applied to Wartsilli Oyj's product portfolio for the 2025 reporting year under methodology version v3. These inputs define the annual emission factors per unit of capacity, which are subsequently applied to the delivered fleet of 54 engines (24 W-26 units and 30 W-32DF units).

| Segment | Annual Running Hours | Average Load Factor | Design Lifetime |
| :--- | :--- | :--- | :--- |
| Container vessels | 6,000 hours | 65% | 25 years |
| Cruise ships | 5,500 hours | 60% | 25 years |
| Power plants | 4,000 hours | 80% | 30 years |

These assumptions reflect refined understanding of fleet telemetry data and commercial service contracts. Specifically, the average load factor for container vessels has been adjusted down to 65% from the previous 70%, driven by observed variations in port dwell times and route efficiency. This adjustment differentiates the W-26 engine (fueled exclusively by MGO) calculations while maintaining consistency for the W-32DF dual-fuel engine regarding operational profiles. The power plant segment retains its 80% load factor, as historical data confirms these installations operate near peak efficiency during their extended 30-year design life, contrasting with the marine segments' shorter 25-year horizons.

Fuel consumption specificities are derived from test-bed curves compliant with ISO 3046 standards, utilizing MGO and diesel-equivalent metrics. For the W-32DF dual-fuel configuration, a baseline scenario assumes 40% LNG utilization over the product lifetime, transitioning to 70% as infrastructure matures. Emission factors for MCO are set at 3.206 tCO2 per tonne of fuel, while LNG is calculated at 2.75 tCO2 per tonne, with methane slip accounting for 3.1 g CH4 per kWh in gas mode using a GWP100 of 29.8. These segmented assumptions ensure that the total Scope 3 Category 11 impact accurately reflects the diverse operational realities across our marine and stationary markets.

## Emission factors and fuel scenarios

The calculation of Scope 3 Category 11 emissions relies on specific fuel emission factors and global warming potential (GWP) values aligned with the latest scientific consensus. For marine gas oil (MGO), the direct CO2 emission factor is set at 3.206 tCO2 per tonne of fuel. For liquefied natural gas (LNG), the corresponding factor is 2.75 tCO2 per tonne. Methane slip, relevant specifically for the W-32DF dual-fuel engines operating in gas mode, is calculated using a global warming potential (GWP100) of 29.8 as defined by the IPCC AR6 assessment report. The specific methane slip rate applied to the W-32DF is 3.1 g CH4 per kWh. Specific fuel consumption rates for these engines are derived from test-bed curves conforming to ISO 3046 standards, utilizing diesel-equivalent metrics; for instance, the W-32DF consumes approximately 180 g/kWh at a 75% load point.

For the W-32DF dual-fuel segment, two distinct fuel deployment scenarios are modeled over the product lifetime: a baseline scenario assuming 40% LNG usage and a transition scenario assuming 70% LNG usage. These scenarios reflect evolving market conditions and regulatory pressure towards lower-carbon fuels. The baseline scenario utilizes the 40% LNG mix as the default for fleet-wide calculations unless specified otherwise, while the transition scenario represents a higher adoption rate of LNG.

The application of these factors to the reporting year 2025 deliveries yields the following results. Under the v3 baseline assumption (combining the 24 W-26 units and 30 W-32DF units), the total Scope 3 Category 11 emissions amount to 20,466,230 tCO2e. This is disaggregated as 5,183,696 tCO2e for the W-26 fleet and 15,282,534 tCO2e for the W-32DF fleet. In contrast, the v3 transition scenario results in a total of 20,536,441 tCO2e. It is noted that applying the same delivery volumes under the previous methodology version (v2) would have resulted in a baseline emission figure of 20,063,314 tCO2e, indicating an increase of +2.0% when moving from v2 to v3 baseline calculations.

## Changes from the previous version

This section details the updates to the methodology for calculating Scope 3 Category 11 emissions, transitioning from version v2 (approved 2024-03-15) to version v3 (approved 2025-09-30). Both versions cover direct use-phase emissions, including tank-to-wake CO₂ and methane slip for gas operations. The scope remains limited to delivered units: 24 W-26 engines and 30 W-32DF engines, distributed across container vessels, cruise ships, and power plant applications.

The primary revision in v3 addresses the average load factor assumption for container vessels, adjusted downward to reflect reduced operational intensity observed in recent fleet telemetry data. Additionally, the design lifetime assumption for power plant applications has been updated from 25 years to 30 years to align with current service contract durations, whereas cruise ships retain their 25-year assumption unchanged. These adjustments aim to enhance the accuracy of annual emission factors per unit capacity.

The impact of these changes on the reported total emissions is outlined below:

| Application | Assumption Change (v2 vs v3) | Operational Impact |
| :--- | :--- | :--- |
| Container vessels | Load factor reduced from 70% to 65% | Lower annual CO₂ intensity per unit; reflects realistic throughput. |
| Cruise ships | No change | Assumptions remain consistent with historical operation data. |
| Power plants | Lifetime extended from 25 years to 30 years | Spreads total lifetime emissions over a longer period, reducing annual impact. |

Consequently, the baseline calculation for the 54 delivered engines increased by 2.0% compared to v2 results (from 20,063,314 tCO₂e under v2 to 20,466,230 tCO₂e under v3 baseline). The specific fuel consumption inputs remain derived from ISO 3046 test-bed curves, utilizing MGO and LNG emission factors of 3.206 tCO₂/t and 2.75 tCO₂/t respectively, with methane slip at 3.1 g CH₄/kWh for W-32DF in gas mode. This upward revision ensures the reporting framework better reflects actual fleet performance and contractual realities.

## Results summary

The application of methodology version v3 yields updated Scope 3 Category 11 totals for the reporting year 2025, reflecting refined operating assumptions and fuel scenarios. Under the current v3 baseline scenario, the total estimated emissions across all delivered units amount to 20,466,230 tCO2e. This aggregate is composed of 5,183,696 tCO2e attributable to the W-26 engine portfolio and 15,282,534 tCO2e from the W-32DF engines. The W-32DF contribution includes both direct CO2 from fuel combustion and indirect emissions due to methane slip during gas-mode operation.

When evaluating the transition scenario for the dual-fuel engines, where LNG consumption increases to 70% over the asset lifetime, the total estimated emissions rise slightly to 20,536,441 tCO2e. This represents a +0.3% increase relative to the v3 baseline. Although switching to higher volumes of LNG lowers the direct CO2 emission factor (from 3.206 tCO2/t for MGO to 2.75 tCO2/t for LNG), this benefit is partially offset by the release of methane slip, calculated at 3.1 g CH4/kWh with a GWP100 of 29.8 according to IPCC AR6. Consequently, the net carbon footprint remains relatively stable despite the fuel mix shift.

Comparatively, shifting from the previous v2 methodology to v3 results in an overall increase of +2.0% (from 20,063,314 tCO2e). This divergence is driven primarily by the adjustment of average load factors for container vessels from 70% down to 65%, based on recent fleet telemetry data indicating lower utilization rates than previously projected.

## Limitations and review cycle

This methodology relies on specific fleet telemetry and operational assumptions that introduce inherent estimation uncertainty. The calculation excludes indirect use-phase emissions, focusing strictly on direct tank-to-wake CO₂ and methane slip for gas operations. Specific fuel consumption data is derived from test-bed curves rather than real-time in-vessel measurements; for instance, the W-32DF assumes a consumption of 180 g/kWh at 75% load. Consequently, actual emissions may deviate based on real-world operating profiles that differ from the modeled average loads and running hours.

The transition from power plant lifetime assumptions of 25 years to 30 years in version v3 reflects updated service contracts rather than universal industry standards. Furthermore, the baseline scenario assumes a 40% LNG utilization rate for W-32DF engines, while a transition scenario projects 70%. These fuel mix projections are external variables subject to market volatility. The total estimated emissions under the v3 baseline are 20,466,230 tCO2e, compared to 20,063,314 tCO2e under the previous methodology for identical deliveries. A sensitivity analysis indicates a potential variance of up to +0.3% when shifting between fuel scenarios.

This document is reviewed annually by the Sustainability Team, with the next scheduled approval due in September 2026. Any significant deviations in fleet performance or new regulatory emission factors will trigger an immediate methodology update.

---
SYNTHETIC - Wartsilli test corpus | job P01 | model qwen3.5:9b
