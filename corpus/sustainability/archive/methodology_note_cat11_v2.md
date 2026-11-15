# Methodology note: Scope 3 Category 11 - use of sold products (v2)

Author: Anna Virtanen, Sustainability Analyst  
Date: 2024-03-15  

## Document control

This methodology note serves as the official internal standard for calculating Scope 3 Category 11 emissions associated with the use of sold products. It is intended to provide a consistent framework for internal reporting and to serve as a primary reference for external auditors during the verification of Wartsilli Oyj’s annual sustainability reports.

The document is managed by the Sustainability Department. Any modifications to the underlying calculation logic, emission factors, or product-specific assumptions must undergo a formal review process before being updated in the master version.

| Attribute | Details |
| :--- | :--- |
| Document Owner | Anna Virtanen, Sustainability Analyst |
| Approver | Heidi Nieminen, Head of Sustainability |
| Version | v2 |
| Approval Date | 2024-03-15 |
| Status | Approved |

**Related Documents**
- Wartsilli Oyj Corporate Sustainability Policy (v4)
- Scope 3 Emissions Reporting Framework (v1.2)
- LCA Methodology for Marine Engines and Power Plants (v3.0)

## Purpose and scope

The primary objective of this methodology note is to establish a standardized, transparent framework for quantifying the carbon footprint associated with the use-phase of products sold by Wartsilli Oyj. As a manufacturer of heavy-duty marine engines and power plants, the majority of our carbon impact occurs during the operation of our machinery. Therefore, reporting Scope 3 Category 11 emissions is essential for our commitment to transparency and for providing our clients with accurate data regarding the lifecycle environmental impact of their fleet investments.

The scope of this methodology covers direct use-phase emissions, specifically focusing on the tank-to-wake CO2 emissions and methane slip during gas operation. This note applies to the following product portfolio:

| Product Model | Power Rating |
|-----------------|--------------|
| W-14           | 0.9 MW       |
| W-20           | 1.5 MW       |
| W-26           | 3.9 MW       |
| W-31           | 7.1 MW       |
| W-32DF         | 8.6 MW       |
| W-34DF         | 9.6 MW       |
| W-38           | 8.5 MW       |
| W-46F          | 14.3 MW      |
| W-50DF         | 17.7 MW      |
| W-25SG         | 10.6 MW      |

This methodology version v2 is designed to calculate the emissions for the 2025 deliveries. It is intended for use by the Sustainability Department for internal reporting and by external auditors during the annual verification process. The document ensures that all calculations remain consistent across different markets and vessel types by applying uniform assumptions for running hours, average loads, and lifetimes as specified in the subsequent sections of this note.

## Reporting boundary and calculation method

Author: Anna Virtanen, Sustainability Analyst
Date: 2024-03-15
Status: Approved

The reporting boundary for Scope 3 Category 11 emissions is strictly limited to the direct use-phase emissions of products sold by Wartsilli Oyj. This includes "tank-to-wake" CO2 emissions, which account for the combustion of fuels during operation, as well as methane slip specifically for engines operating on gas fuels. Emissions related to the manufacturing process, logistics, or end-of-life recycling are excluded from this specific category and are accounted for in other Scope 3 categories.

The products included within this reporting boundary are the following engine models: W-14 (0.9 MW), W-20 (1.5 MW), W-26 (3.9 MW), W-31 (7.1 MW), W-32DF (8.6 MW), W-34DF (9.6 MW), W-38 (8.5 MW), W-46F (14.3 MW), W-50DF (17.7 MW), and W-25SG (10.6 MW).

### Calculation Logic
To ensure consistency across different product lines and customer segments, Wartsilli Oyj utilizes a standardized calculation logic. The total emissions are derived by multiplying the volume of units sold by the operational characteristics and the specific emission intensity of the fuel consumed.

The primary formula used for these calculations is:
Units Sold × Rated Power × Average Load × Running Hours per Year × Lifetime × Specific Fuel Consumption × Emission Factor + Methane Slip (for gas operation)

### Definition of Terms
To maintain clarity for internal reviewers and external auditors, the variables within the formula are defined as follows:

| Term | Description |
| :--- | :--- |
| Units Sold | The total number of units delivered to customers within the reporting period. |
| Rated Power | The maximum power output of the specific engine model in MW. |
| Average Load | The anticipated percentage of maximum power utilized during operation. |
| Running Hours | The expected annual operational hours based on the vessel or plant type. |
| Lifetime | The projected operational lifespan of the machinery in years. |
| Specific Fuel Consumption | The amount of fuel consumed per unit of power produced. |
| Emission Factor | The carbon intensity of the fuel (e.g., MGO or LNG). |
| Methane Slip | The additional CO2e calculated from unburnt methane, using the GWP100 of 29.8. |

## Use-phase assumptions by segment

To ensure consistency across our reporting, Wartsilli Oyj adopts specific use-phase assumptions for different product segments. These assumptions are critical because they standardize the operational profile used to calculate the Scope 3 Category 11 emissions for our entire portfolio.

The following table summarizes the operational parameters adopted under methodology version v2, approved on 2024-03-15:

| Product Segment | Annual Running Hours | Average Load Factor | Service Lifetime |
| :--- | :--- | :--- | :--- |
| Container Vessels | 6000 running hours per year | 70% | 25 years |
| Cruise Ships | 5500 running hours per year | 60% | 25 years |
| Power Plants | 4000 running hours per year | 80% | 25 years |

### Segment Rationale
The assumptions listed above are derived from historical performance data and primary technical specifications provided by our customers. For the container vessel segment, which includes engines such as the W-32DF, W-34DF, and W-50DF, we assume a high utilization rate of 6000 running hours per year to reflect the continuous nature of global logistics. The 70% average load factor accounts for varying speeds and port operations while maintaining a high capacity utilization.

For cruise ships, the lower average load factor of 60% reflects the specific propulsion requirements and auxiliary power demands of passenger vessels. The running hours are adjusted to 5500 per year to align with typical seasonal deployment patterns. 

The power plant segment, which includes our larger units like the W-46F and the W-25SG, assumes a steady-state operation. This is characterized by a high average load factor of 80% and 4000 running hours per year, reflecting the baseload requirements of stationary power generation. All segments assume a 25-year lifetime to align with the standard depreciation and service cycle of heavy-duty marine engines and power plants. These figures are utilized to calculate the total "tank-to-wake" impact for the 2025 deliveries, resulting in a baseline of 64,175,969 tCO2e.

## Emission factors and fuel scenarios

To ensure the accuracy of the Scope 3 Category 11 calculations for the 2025 deliveries, Wartsilli Oyj utilizes standardized emission factors and specific fuel scenarios. These values are applied to the operational profiles defined in the previous section to derive the total carbon footprint of the sold products.

### Fuel Emission Factors
The calculation of tank-to-wake CO2 emissions is based on the following emission factors, which represent the carbon intensity of the primary fuels used in our marine and power plant engines:

| Fuel Type | Emission Factor | Unit |
| :--- | :--- | :--- |
| Marine Gas Oil (MGO) | 3.206 | tCO2/t fuel |
| Liquefied Natural Gas (LNG) | 2.75 | tCO2/t fuel |

### Methane Slip and GWP
For engines operating on gas fuels, Wartsilli Oyj accounts for methane slip as a component of the Category 11 emissions. In accordance with international standards, we apply the methane Global Warming Potential (GWP100) of 29.8, as specified by the IPCC AR6 report. This factor is essential for capturing the full climate impact of gas combustion during the use-phase.

### Dual-Fuel Scenarios
For dual-fuel (DF) models, specifically the W-32DF, W-34DF, and W-50DF, the methodology distinguishes between two operational scenarios to reflect current market trends and decarbonization trajectories. The baseline scenario represents current standard operations, while the transition scenario reflects a higher adoption of gas fuels.

| Scenario | Fuel Mix for W-32DF |
| :--- | :--- |
| Baseline | 40% LNG |
| Transition | 70% LNG |

These factors were integrated into the methodology version v2, approved on 2024-03-15, to achieve the reported baseline result of 64,175,969 tCO2e for 2025 deliveries.

## Results summary

Based on the methodology established in version v2, approved on 2024-03-15, the following results summary details the Scope 3 Category 11 emissions for the 2025 delivery cycle. These figures represent the direct use-phase emissions, specifically encompassing tank-to-wake CO2 plus methane slip in gas operation, across the full product portfolio.

The products included in this calculation are the W-14 (0.9 MW), W-20 (1.5 MW), W-26 (3.9 MW), W-31 (7.1 MW), W-32DF (8.6 MW), W-34DF (9.6 MW), W-38 (8.5 MW), W-46F (14.3 MW), W-50DF (17.7 MW), and W-25SG (10.6 MW).

The total Scope 3 Category 11 result for the 2025 deliveries under the baseline scenario is 64,175,969 tCO2e.

### Scenario Comparison for W-32DF
A specific analysis was conducted for the W-32DF (8.6 MW) model to evaluate the impact of shifting fuel mixes.

| Scenario | LNG Proportion | Resulting Impact Observation |
| :--- | :--- | :--- |
| Baseline | 40% LNG | Standard operational profile |
| Transition | 70% LNG | Reduced CO2 vs. Baseline |

While the transition scenario increases the LNG proportion to 70%, it is important to note that the reduction in CO2 emissions is partially offset by methane slip. Under the IPCC AR6 standard, methane has a GWP100 of 29.8. Consequently, the net carbon footprint reduction is less significant than the drop in CO2 alone would suggest, as the high global warming potential of methane slip remains a critical factor in our tank-to-wake calculations.

## Limitations and review cycle

While the methodology version v2 provides a robust framework for quantifying Scope 3 Category 11 emissions, several factors contribute to the inherent uncertainty of these calculations. The primary limitation stems from the reliance on standardized operational profiles and average load factors. Because actual vessel operations and power plant utilization vary significantly between different owners and geographical regions, the estimated emissions may deviate from real-world performance.

### Data Quality and Uncertainty
The calculation assumes a fixed 25 years lifetime for all products. Furthermore, the inclusion of methane slip in gas operation relies on the IPCC AR6 GWP100 value of 29.8, which is a standardized proxy for complex chemical processes. The following table summarizes the primary sources of uncertainty:

| Source of Uncertainty | Impact Level | Description |
| --- | --- | --- |
| Operational Load | Medium | Deviation from assumed 60%-80% average loads. |
| Maintenance Intervals | Low | Impact of engine degradation over the 25-year lifetime. |
| Fuel Quality Variation | Medium | Variations in the specific carbon intensity of MGO and LNG. |

### Review Cycle
To maintain the integrity of our sustainability reporting, this methodology is subject to a mandatory annual review. The next formal audit of the Scope 3 Category 11 calculation logic is scheduled for 2025-03-15. During this cycle, Wartsilli Oyj will evaluate new fuel emission factors, updated methane slip data, and feedback from the 2025 delivery cycle to refine the accuracy of the 64,175,969 tCO2e baseline result.

---
SYNTHETIC - Wartsilli test corpus | job P10 | model gemma4:12b
