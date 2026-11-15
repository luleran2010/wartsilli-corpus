# Methodology note: Scope 3 Category 11 - use of sold products (v3)

Author: Anna Virtanen, Sustainability Analyst  
Date: 2025-09-30  

## Document control

This methodology note serves as the official internal standard for calculating Scope 3 Category 11 emissions related to the use of sold products for the 2025 reporting period. It provides the framework for estimating the carbon footprint of Wartsilli Oyj's marine engines and power plants across their operational lifecycles.

The document is maintained by the Sustainability Department and is subject to periodic review to ensure alignment with evolving international reporting standards and internal technical specifications.

### Document Metadata

| Attribute | Details |
| :--- | :--- |
| **Document Owner** | Anna Virtanen, Sustainability Analyst |
| **Approver** | Heidi Nieminen, Head of Sustainability |
| **Version** | v3 |
| **Approval Date** | 2025-09-30 |
| **Status** | Approved |
| **Supersedes** | Version v2 (Approved 2024-03-15) |
| **Reference Documents** | ISO 3046, IPCC AR6 Guidelines, Wartsilli Fleet Telemetry Report 2024 |

## Purpose and scope

The primary purpose of this methodology note is to establish a standardized, transparent, and auditable framework for calculating Scope 3 Category 11 emissions (use of sold products) for Wartsilli Oyj. As a leading manufacturer of marine engines and power plants, acknowledging the carbon footprint of our products during their operational life is critical for our corporate sustainability goals and for providing accurate data to our stakeholders and regulatory bodies.

This document specifically covers the reporting year 2025. The scope is limited to direct use-phase emissions, defined as tank-to-wake CO2 emissions plus methane slip for units operating in gas mode. Indirect use-phase emissions are explicitly excluded from these calculations. The methodology applies to the following engines delivered in 2025:

| Product Model | Power (MW) | Fuel Type | Quantity Delivered (2025) |
| :--- | :--- | :--- | :--- |
| W-14 | 0.9 MW | MGO | 12 |
| W-20 | 1.5 MW | MGO | 24 |
| W-26 | 3.9 MW | MGO | 24 |
| W-31 | 7.1 MW | MGO | 12 |
| W-32DF | 8.6 MW | Dual-Fuel (MGO/LNG) | 30 |
| W-34DF | 9.6 MW | Dual-Fuel (MGO/LNG) | 20 |
| W-38 | 8.5 MW | MGO | 8 |
| W-46F | 14.3 MW | MGO | 10 |
| W-50DF | 17.7 MW | Dual-Fuel (MGO/LNG) | 10 |
| W-25SG | 10.6 MW | Gas (LNG only) | 10 |

This methodology note is intended for use by the Sustainability Department, internal auditors, and external verification bodies to ensure consistency in carbon accounting. It replaces version v2, which was approved on 2024-03-15. This version (v3) was approved on 2025-09-30 by Heidi Nieminen, Head of Sustainability.

## Reporting boundary and calculation method

Author: Anna Virtanen, Sustainability Analyst
Date: 2025-09-30

### Reporting boundary and calculation method

The reporting boundary for Scope 3 Category 11 emissions is strictly limited to direct use-phase emissions. This follows a "tank-to-wake" approach, which accounts for the carbon dioxide (CO2) released during the combustion of fuel and includes methane slip specifically for engines operating in gas mode. Indirect use-phase emissions, such as those associated with the manufacturing of spare parts or the electricity used to power the vessel's auxiliary systems (unless powered by the engine in scope), are excluded from this specific calculation to maintain a clear focus on the primary propulsion and power generation footprint.

The calculation logic for the 2025 reporting year is applied to all 160 units delivered during the period. The methodology employs a bottom-up approach, calculating the total carbon footprint based on the technical specifications of the engine, the projected operational profile of the customer's asset, and the chemical properties of the fuel consumed.

The calculation formula is defined as:
Units Sold x Rated Power x Average Load x Annual Running Hours x Lifetime x Specific Fuel Consumption x Emission Factor + Methane Slip

### Definition of variables

To ensure consistency across all product segments, the following definitions apply to the formula:

*   **Units Sold:** The total quantity of a specific engine model delivered in 2025.
*   **Rated Power:** The nominal power output of the engine model in MW.
*   **Average Load:** The expected percentage of the rated power utilized during operation (e.g., 65% for container vessels).
*   **Annual Running Hours:** The expected number of operational hours per year.
*   **Lifetime:** The projected operational lifespan of the engine in years.
*   **Specific Fuel Consumption (SFC):** The amount of fuel consumed per unit of energy produced, derived from test-bed curves (ISO 3046).
*   **Emission Factor:** The standard CO2 emission factor for the specific fuel type (MGO or LNG).
*   **Methane Slip:** For gas-mode operation, the methane leakage is calculated by multiplying the gas energy output by the methane slip rate, then applying the IPCC AR6 GWP100 value of 29.8.

### Calculation Logic Summary

The calculation is performed separately for each product model to account for varying fuel types and operational profiles. For dual-fuel engines (W-32DF, W-34DF, W-50DF), the calculation incorporates the baseline fuel scenario (40% LNG) and the transition scenario (70% LNG). For gas-only engines (W-25SG), the calculation is based exclusively on LNG consumption.

## Use-phase assumptions by segment

To ensure consistency in our Scope 3 Category 11 calculations, Wartsilli Oyj utilizes standardized operational assumptions for different product segments. These assumptions represent the expected behavior of our engines and power plants over their full operational lifecycle. The following table summarizes the assumptions adopted in methodology version v3, approved on 2025-09-30.

| Product Segment | Annual Running Hours | Average Load (%) | Lifetime (Years) |
| :--- | :--- | :--- | :--- |
| Container Vessels | 6000 | 65% | 25 |
| Cruise Ships | 5500 | 60% | 25 |
| Power Plants | 4000 | 80% | 30 |

### Rationale for Segment Assumptions

The assumptions selected for version v3 are grounded in a combination of historical performance data and contractual commitments. For the container vessel segment, the average load was adjusted to 65% in this version. This change from the 70% load assumed in v2 is a direct result of our analysis of fleet telemetry data, which indicated a lower average operational load for these specific configurations in real-world maritime environments.

For the cruise ship segment, the assumptions remain unchanged from the previous version, maintaining a 60% average load and 5500 running hours per year.

A significant update in version v3 concerns the power plant segment. The estimated lifetime for these units has been extended to 30 years. This adjustment was made to align our carbon reporting with the standard service contracts provided by Wartsilli Oyj for stationary power generation. By aligning the reporting lifetime with the actual contractual service period, we ensure that the Scope 3 Category 11 emissions more accurately reflect the intended operational duration of the equipment.

These parameters are applied across all products in scope, including the W-14, W-20, W-26, W-31, W-32DF, W-34DF, W-38, W-46F, W-50DF, and W-25SG models. These figures serve as the foundation for calculating the total CO2e emissions over the estimated lifetime of the 160 engines delivered in 2025.

## Emission factors and fuel scenarios

To ensure accurate quantification of Scope 3 Category 11 emissions, Wartsilli Oyj applies specific emission factors and fuel consumption parameters derived from standardized test-bed curves. All specific fuel consumption values are sourced from ISO 3046 (MGO / diesel-equivalent, test bed) data. For example, the W-32DF engine is calculated at a consumption rate of 183 g/kWh at 75% load.

The following table outlines the primary emission factors utilized in the v3 methodology, approved on 2025-09-30:

| Fuel Type | Emission Factor (tCO2/t fuel) | Methane Slip (CH4) | GWP100 (IPCC AR6) |
| :--- | :--- | :--- | :--- |
| MGO | 3.206 | N/A | N/A |
| LNG | 2.75 | 3.0 g CH4/kWh (W-32DF) | 29.8 |

For dual-fuel engines including the W-32DF, W-34DF, and W-50DF, the methodology accounts for both MGO and LNG consumption. The W-25SG is treated as an LNG-only gas engine. 

Two distinct fuel scenarios are modeled to reflect market evolution and decarbonization pathways:
1. **Baseline Scenario:** Assumes a 40% LNG share over the operational lifetime for dual-fuel engines.
2. **Transition Scenario:** Assumes a 70% LNG share over the operational lifetime for dual-fuel engines.

Methane slip is specifically accounted for in gas mode for the W-32DF engine, utilizing the IPCC AR6 GWP100 value of 29.8 to convert methane emissions into CO2 equivalent (tCO2e). These factors are applied consistently across all 160 units delivered in 2025 to ensure a standardized comparison between the baseline and transition scenarios.

## Changes from the previous version

This section outlines the technical modifications made when transitioning from methodology version v2 (approved 2024-03-15) to the current version v3 (approved 2025-09-30). The primary objective of these revisions was to enhance the accuracy of Scope 3 Category 11 calculations by aligning theoretical assumptions with observed operational data and contractual realities.

The following table highlights the specific adjustments made to the operational assumptions:

| Product Segment | Parameter | Version v2 (2024-03-15) | Version v3 (2025-09-30) |
| :--- | :--- | :--- | :--- |
| Container Vessels | Average Load (%) | 70% | 65% |
| Power Plants | Lifetime (Years) | 25 | 30 |

**Reasoning for Adjustments**
The reduction in the average load for the container vessel segment from 70% to 65% is a direct result of our internal analysis of fleet telemetry. This data indicated that engines in container vessels operate at a lower average load than previously estimated in v2. Furthermore, the adjustment of the power plant lifetime from 25 years to 30 years was implemented to ensure that our carbon accounting aligns with the standard service contracts provided by Wartsilli Oyj, reflecting a more accurate long-term operational horizon.

**Impact on Reported Totals**
These refinements have had a measurable impact on our reported Scope 3 Category 11 emissions. When applying the current 2025 delivery figures (Total 160 units) to the methodology, the transition from v2 to v3 results in a +3.6% increase in reported emissions. Specifically, the v2 baseline for these same deliveries would have been 64,175,969 tCO2e, whereas the v3 baseline results in 66,499,825 tCO2e. While the v3 transition scenario remains slightly lower than the v3 baseline (a reduction of -0.2% to 66,388,832 tCO2e), the upward shift from v2 confirms that our previous estimates were slightly understated due to the optimistic load assumptions.

## Results summary

The following section summarizes the Scope 3 Category 11 results calculated using the methodology version v3, approved on 2025-09-30. These figures represent the direct use-phase emissions (tank-to-wake CO2 plus methane slip in gas operation) for the 160 engines delivered in 2025.

### Category 11 Results by Product (v3 Baseline)

The total Scope 3 Category 11 emissions for the baseline scenario under methodology v3 is 66,499,825 tCO2e. The breakdown by product is as follows:

| Product | Units Delivered | Emissions (tCO2e) |
| :--- | :--- | :--- |
| W-14 (0.9 MW) | 12 | 602,731 |
| W-20 (1.5 MW) | 24 | 2,130,853 |
| W-26 (3.9 MW) | 24 | 5,445,131 |
| W-31 (7.1 MW) | 12 | 4,845,019 |
| W-32DF (8.6 MW) | 30 | 14,394,374 |
| W-34DF (9.6 MW) | 20 | 10,640,167 |
| W-38 (8.5 MW) | 8 | 3,905,913 |
| W-46F (14.3 MW) | 10 | 8,073,363 |
| W-50DF (17.7 MW) | 10 | 10,042,439 |
| W-25SG (10.6 MW) | 10 | 6,419,835 |
| **Total** | **160** | **66,499,825** |

### Scenario Comparison and Methodology Impact

Under the transition scenario (70% LNG for dual-fuel engines), the total emissions are 66,388,832 tCO2e, representing a minor reduction of -0.2% compared to the v3 baseline. This relatively small decrease is primarily attributed to the methane slip in gas mode. While the transition to LNG significantly reduces the direct CO2 emissions (based on the LNG emission factor of 2.75 tCO2/t fuel), the methane slip—calculated at 3.0 g CH4/kWh for the W-32DF and factored into other gas-mode operations—offsets a substantial portion of these gains when adjusted by the GWP100 of 29.8.

Furthermore, the transition from methodology v2 (approved 2024-03-15) to v3 results in a +3.6% increase in total emissions (from 64,175,969 tCO2e to 66,499,825 tCO2e). This increase is driven by the updated operational assumptions, specifically the adjustment of container vessel average loads to 65% and the extension of the power-plant lifetime to 30 years to align with service contracts.

## Limitations and review cycle

The Scope 3 Category 11 emissions calculations presented in this methodology note are based on a combination of observed fleet telemetry and standardized operational assumptions. While the transition to version v3 (approved 2025-09-30) incorporates more precise load factors for container vessels and updated service contract lifespans for power plants, inherent uncertainties remain.

### Data Quality and Uncertainty
The primary limitations of this calculation include:
1. **Assumption Dependency:** The use of fixed running hours (e.g., 6000 hours for container vessels) and average loads (e.g., 65% for container vessels) represents a statistical mean. Actual realized emissions may vary based on specific route profiles and varying fuel quality.
2. **Fuel Scenarios:** The baseline 40% LNG over lifetime assumption for dual-fuel engines (W-32DF, W-34DF, W-50DF) is a predictive model. Actual transition paths may differ significantly from this projection.
3. **Methane Slip:** The methane slip calculation for the W-32DF (3.0 g CH4/kWh) is based on controlled test-bed curves and may fluctuate under varying operational conditions.

### Review Cycle
To ensure the continued accuracy of these figures, Wartsilli Oyj will perform an annual review of the Scope 3 Category 11 methodology. This review cycle will include:
*   Validation of specific fuel consumption against the latest ISO 3046 test-bed data.
*   Adjustment of load factors and running hours based on updated annual telemetry reports.
*   Re-evaluation of methane slip and emission factors in accordance with the latest IPCC AR6 updates.

The next methodology review is scheduled for completion by 2026-09-30.

---
SYNTHETIC - Wartsilli test corpus | job P01 | model gemma4:12b
