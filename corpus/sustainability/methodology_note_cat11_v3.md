# Methodology note: Scope 3 Category 11 - use of sold products (v3)

Author: Anna Virtanen, Sustainability Analyst  
Date: 2025-09-30  

## Document control


This methodology note establishes the standardized framework for calculating Scope 3 Category 11 emissions (Use of Sold Products) for Wartsilli Oyj. It serves as the primary internal reference for sustainability reporting and provides the necessary technical basis for external auditing. This document is subject to formal review and version control to ensure consistency in carbon accounting across all product lines.

| Field | Details |
| :--- | :--- |
| **Document Owner** | Anna Virtanen, Sustainability Analyst |
| **Approver** | Heidi Nieminen, Head of Sustainability |
| **Version** | v3 |
| **Approval Date** | 2025-09-30 |
| **Status** | Approved |
| **Supersedes** | Version v2 (Approved 2024-03-15) |
| **Reference Docs** | ISO 3046, IPCC AR6 Guidelines |

## Purpose and scope


The primary objective of this methodology note is to establish a transparent, reproducible, and auditable framework for calculating Scope 3 Category 11 emissions (Use of Sold Products) for Wartsilli Oyj. As a manufacturer of high-performance marine engines and power plants, Wartsilli Oyj recognizes that the majority of its carbon footprint occurs during the operational phase of its products. Reporting these emissions is essential for our commitment to transparency, alignment with international sustainability standards, and providing accurate data to our stakeholders and clients regarding the lifecycle environmental impact of our technology.

The scope of this document is specifically limited to the direct use-phase emissions of products delivered during the reporting year 2025. These calculations focus on "tank-to-wake" CO2 emissions, including methane slip for gas-operated engines. Indirect use-phase emissions (such as infrastructure construction or secondary logistics) are explicitly excluded from this boundary to maintain a focused analysis on the machinery's primary operation.

The products covered by this methodology are the W-26 (3.8 MW, fuel MGO) and the W-32DF (9.3 MW, dual-fuel MGO and LNG). The report covers a total of 54 units delivered in 2025, categorized by their primary application: container vessels, cruise ships, and power plants.

This document serves as the mandatory internal reference for the Sustainability Department and the Finance Team during the preparation of the annual sustainability report. Furthermore, it provides the technical basis for external auditors to verify the integrity of the reported figures.

| Scope Parameter | Description |
| :--- | :--- |
| **Reporting Year** | 2025 |
| **Included Products** | W-26 (Marine), W-32DF (Marine/Power Plant) |
| **Emission Boundary** | Direct use-phase (Tank-to-Wake) |
| **Excluded Emissions** | Indirect use-phase emissions |
| **Primary Stakeholders** | Sustainability Department, Internal Auditors, External Reviewers |

## Reporting boundary and calculation method


The reporting boundary for Scope 3 Category 11 emissions is strictly limited to direct use-phase emissions, specifically "tank-to-wake" CO2 emissions and methane slip during gas operation. This means the calculation accounts for the carbon released from the point of fuel consumption to the exhaust. Indirect use-phase emissions, such as the carbon footprint associated with the extraction, refining, and transport of fuels to the vessel or power plant, are excluded from this specific scope and are accounted for under other categories of the Scope 3 inventory.

The calculation methodology is designed to estimate the total lifetime emissions of the engines delivered in 2025. The logic follows a bottom-up approach where the emissions are derived from the technical specifications of the units, the operational profile of the customer segment, and the specific fuel consumption curves.

The calculation formula is as follows:

Units Sold x Rated Power x Load x Hours x Lifetime x Specific Fuel Consumption x Emission Factor + Methane Slip (for gas operation)

The following table defines the variables used in this formula:

| Variable | Definition | Description |
| :--- | :--- | :--- |
| **Units Sold** | Number of units delivered | The total count of engines delivered in the reporting year (e.g., 24 units of W-26 and 30 units of W-32DF). |
| **Rated Power** | Nominal power output | The maximum power capacity of the engine (e.g., 3.8 MW for W-26 or 9.3 MW for W-32DF). |
| **Load** | Average operational load | The percentage of rated power typically utilized during the operation of the specific vessel or plant segment. |
| **Hours** | Annual running hours | The estimated number of hours the engine operates per year based on segment-specific telemetry. |
| **Lifetime** | Expected service life | The projected number of years the engine remains in operation before decommissioning. |
| **Specific Fuel Consumption (SFC)** | Fuel consumed per unit of energy | Derived from test-bed curves (ISO 3046) representing the fuel mass required to produce one kWh of power. |
| **Emission Factor** | CO2 conversion factor | The coefficient used to convert fuel mass to CO2 equivalent (e.g., 3.206 tCO2/t for MGO). |
| **Methane Slip** | Fugitive methane | The additional CH4 emissions specifically for dual-fuel units (W-32DF) operating in gas mode. |

By applying these parameters, Wartsilli Oyj ensures that the Scope 3 Category 11 data reflects the actual expected performance of our products across different maritime and industrial applications.

## Use-phase assumptions by segment


To ensure consistency in our Scope 3 Category 11 reporting, Wartsilli Oyj utilizes standardized operational assumptions for each primary product segment. These assumptions represent the projected lifecycle behavior of the engines and power plants delivered in 2025, used to calculate the total embodied emissions over the product's operational lifespan.

The following table outlines the parameters used in methodology version v3:

| Product Segment | Annual Running Hours | Average Load | Lifetime |
| :--- | :--- | :--- | :--- |
| Container Vessels | 6000 | 65% | 25 years |
| Cruise Ships | 5500 | 60% | 25 years |
| Power Plants | 4000 | 80% | 30 years |

The rationale for these specific parameters is derived from a combination of historical performance data and contractual obligations. For the container vessel segment, the average load assumption was adjusted from 70% in version v2 to 65% in version v3. This change is directly informed by recent fleet telemetry data which indicated that container vessels operate at a lower sustained load than previously modeled.

For the cruise ship segment, the assumptions remain unchanged from the previous version, maintaining a 60% average load and 5500 running hours per year.

The most significant adjustment in version v3 concerns the power plant segment. The assumed lifetime has been extended from 25 years to 30 years. This alignment ensures that our carbon accounting reflects the actual service contracts and maintenance cycles established by Wartsilli Oyj for stationary power plant installations. 

All specific fuel consumption (SFC) figures used in these calculations are derived from our official test-bed curves (ISO 3046, MGO / diesel-equivalent, test bed). For example, the W-32DF engine is modeled at 180 g/kWh at 75% load. These inputs are critical for accurately scaling the emissions from the units delivered in 2025 (24 units of W-26 and 30 units of W-32DF) across their respective lifetimes.

## Emission factors and fuel scenarios


The calculation of Scope 3 Category 11 emissions relies on standardized emission factors and specific fuel consumption metrics derived from our internal test-bed curves. To maintain consistency with international standards, all calculations utilize the ISO 3046 test-bed curves for MGO and diesel-equivalent fuels. For example, the W-32DF engine is modeled with a specific fuel consumption of 180 g/kWh at 75% load.

Wartsilli Oyj applies the following direct emission factors for the primary fuels used in our 2025 product portfolio:

| Fuel Type | Emission Factor (tCO2/t fuel) |
|-----------|------------------------------|
| MGO       | 3.206                         |
| LNG       | 2.75                          |

For the W-32DF dual-fuel models, methane slip is accounted for during gas operation. Following the IPCC AR6 guidelines, a Methane GWP100 of 29.8 is applied. The specific methane slip for the W-32DF is calculated at 3.1 g CH4/kWh in gas mode.

To reflect the evolving maritime and energy markets, two distinct fuel scenarios are modeled for the W-32DF units. The baseline scenario assumes a 40% LNG share over the product lifetime, reflecting current market penetration. The transition scenario reflects an accelerated shift toward gas, assuming 70% LNG over the lifetime. These scenarios allow Wartsilli Oyj to communicate the potential carbon reduction benefits of our dual-fuel technology to our clients and stakeholders.

## Changes from the previous version


This section details the technical and operational adjustments made between methodology version v2 (approved 2024-03-15) and the current version v3 (approved 2025-09-30). The primary objective of these revisions was to enhance the accuracy of our Scope 3 Category 11 projections by aligning our assumptions with real-world telemetry data and updated service contract agreements.

The following table summarizes the specific parameter shifts for the 2025 delivery fleet:

| Product Segment | Parameter | Version v2 (2024-03-15) | Version v3 (2025-09-30) | Change Type |
| :--- | :--- | :--- | :--- | :--- |
| Container Vessels | Average Load | 70% | 65% | Decrease |
| Cruise Ships | Average Load | 60% | 60% | No Change |
| Power Plants | Lifetime | 25 years | 30 years | Increase |

**Rationale for Adjustments**
The primary driver for the modification of the container vessel average load from 70% to 65% was the analysis of fleet telemetry data. This data indicated that the actual operational load for our W-26 and W-32DF units in container applications is consistently lower than previously estimated. Regarding the power plant segment, the lifetime assumption was extended from 25 years to 30 years to align with our standard long-term service contracts and the increased durability of the heavy-duty power plant configurations.

**Impact on Reported Emissions**
These adjustments have resulted in a measurable shift in our reported Scope 3 Category 11 figures. When applying the v3 methodology to the 54 engines delivered in 2025 (24 units of W-26 and 30 units of W-32DF), the baseline total is 20,466,230 tCO2e. This represents a +2.0% increase compared to the v2 baseline of 20,063,314 tCO2e. The increase is primarily attributed to the extended 30-year lifetime of the power plant units, which outweighs the emission reduction gained from the lower container vessel load assumptions.

## Results summary


The following section summarizes the calculated Scope 3 Category 11 emissions for the 2025 delivery cycle. These figures represent the direct use-phase emissions (tank-to-wake CO2 plus methane slip in gas operation) for the 54 units delivered in 2025, based on the methodology version v3 approved on 2025-09-30.

The results are divided into two primary scenarios: the baseline scenario and the transition scenario. The baseline scenario reflects the current industry standard for fuel mix, while the transition scenario models a higher adoption of LNG for the W-32DF units.

| Product Model | Units Delivered | Segment Breakdown | Baseline Scenario (tCO2e) | Transition Scenario (tCO2e) |
| :--- | :--- | :--- | :--- | :--- |
| W-26 (3.8 MW) | 24 | 18 container, 6 cruise | 5,183,696 | 5,183,696 |
| W-32DF (9.3 MW) | 30 | 10 container, 8 cruise, 12 power plant | 15,282,534 | 15,352,745 |
| **Total** | **54** | - | **20,466,230** | **20,536,441** |

In the v3 baseline scenario, the total calculated emissions are 20,466,230 tCO2e. When compared to the previous v2 methodology (approved 2024-03-15), which yielded 20,063,314 tCO2e for the same deliveries, there is a recorded increase of +2.0%.

A critical observation in these results is the comparison between the v3 transition scenario (20,536,441 tCO2e) and the v3 baseline scenario (20,466,230 tCO2e). The transition scenario shows a +0.3% increase in total emissions despite the higher LNG share (70% vs 40%). This is primarily attributed to the methane slip of 3.1 g CH4/kWh in gas mode. Given the methane GWP100 of 29.8 (IPCC AR6), the high global warming potential of methane slip partially offsets the lower CO2 emissions inherent in the LNG fuel scenario.

## Limitations and review cycle


The calculations presented in this methodology note are subject to inherent uncertainties associated with long-term projections. As the scope of these calculations covers the total lifetime of the products—ranging from 25 years for marine vessels to 30 years for power plants—the figures are highly sensitive to the assumed average load and annual running hours. While the v3 methodology incorporates updated telemetry data to refine these parameters, the use of test-bed curves (ISO 3046) to determine specific fuel consumption introduces a degree of variance compared to actual operational performance in diverse sea conditions.

Furthermore, the Scope 3 Category 11 results are dependent on the accuracy of the emission factors for MGO (3.206 tCO2/t fuel) and LNG (2.75 tCO2/t fuel), as well as the methane slip rate of 3.1 g CH4/kWh. External factors such as changes in global fuel quality and shifting maritime regulations may impact these figures.

To ensure continued accuracy, Wartsilli Oyj adheres to the following review cycle:

| Action Item | Frequency | Responsible Party |
| :--- | :--- | :--- |
| Data Validation | Quarterly | Sustainability Department |
| Methodology Review | Annual | Sustainability Committee |
| Version Update | As required | Sustainability Analyst |

The next formal review of this methodology is scheduled for 2026-09-30 to incorporate updated fleet telemetry and revised service contract data.

**Document Owner:** Anna Virtanen, Sustainability Analyst
**Approver:** Heidi Nieminen, Head of Sustainability

---
SYNTHETIC - Wartsilli test corpus | job P01 | model gemma4:12b
