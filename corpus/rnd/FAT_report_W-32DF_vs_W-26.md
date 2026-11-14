# Factory acceptance test report: specific fuel consumption, W-32DF and W-26

Author: Petri Salo, Senior Test Engineer  
Date: 2025-06-18  

## Summary

This Factory Acceptance Test Report documents the factory acceptance test results for specific fuel consumption of the new W-26 (3.8 MW) and W-32DF (9.3 MW) marine engine models, conducted on Test Bed 2 at the Wartsilli Engine Laboratory. Tests were performed in accordance with ISO 3046 standards using MGO diesel as the fuel source.

The primary objective was to verify efficiency performance across the operational load range. Results indicate that the W-26 consumes 186 g/kWh at 75% load, while the W-32DF achieves a specific fuel consumption of 180 g/kWh under identical conditions in diesel mode. Consequently, at 75% load, the W-32DF demonstrates a superior thermal efficiency, utilizing 3.2% less fuel per kWh compared to the W-26. Performance at other load points was also recorded, with W-32DF showing 205 g/kWh at 25% load and 183 g/kWh at full capacity. Additionally, a separate measurement of methane slip for the W-32DF in gas mode was recorded at 3.1 g CH4/kWh.

Based on these data points, the test confirms that the W-32DF meets its efficiency targets while maintaining competitive performance against established models like the W-26. The engines are considered to have passed the fuel consumption verification criteria for this acceptance phase.

## Test object and setup

The factory acceptance test was executed on Test Bed 2 located within the Wartsilli Engine Laboratory. This facility provides a controlled environment capable of simulating full-load operational conditions for large-scale marine propulsion units. The instrumentation package utilized for this campaign includes high-accuracy mass flow meters, volumetric gas analyzers, and precision torque transducers, all calibrated against traceable standards prior to test initiation. Data acquisition was managed through the central laboratory control system, ensuring synchronized logging of engine parameters, exhaust gas composition, and ambient conditions throughout the duration of the runs.

Two distinct engine configurations were evaluated during this campaign: the W-26 and the W-32DF models. The first unit tested is the W-26, a diesel-engine platform with a rated electrical output of 3.8 MW. This model was operated exclusively using Marine Gas Oil (MGO) as the fuel source. The second configuration is the W-32DF, which features a rated power of 9.3 MW and is designed for dual-fuel operation. For the purposes of this specific acceptance test, the W-32DF was configured to operate in diesel mode using MGO. This setup allowed for a direct comparison of efficiency characteristics between the pure diesel architecture of the W-26 and the diesel-mode performance of the larger W-32DF unit under identical fuel conditions.

All test procedures strictly adhered to ISO 3046 standards regarding the determination of engine capacity, power, speed, and torque. The fuel supply was sourced from a dedicated high-pressure storage tank connected via heated lines to prevent viscosity issues typical of heavier fuels, though MGO requires minimal heating in ambient laboratory temperatures. Ambient temperature and barometric pressure were continuously monitored to calculate air density corrections, ensuring that the reported specific fuel consumption values represent standard conditions as required by the governing international standard.

**Table 1: Engine Specifications and Fuel Configuration**

| Parameter | W-26 Model | W-32DF Model |
| :--- | :--- | :--- |
| **Rated Power** | 3.8 MW | 9.3 MW |
| **Fuel Type** | MGO (Diesel) | MGO (Diesel Mode) |
| **Test Bed** | Test Bed 2 | Test Bed 2 |
| **Standard** | ISO 3046 | ISO 3046 |

## Results

The specific fuel consumption (SFC) curves for both the W-26 and W-32DF engine models were recorded across the full operational load range under ISO 3046 conditions using MGO diesel as the test fuel. The data presented below represents the arithmetic mean of three stabilized cycles per operating point.

| Engine Model | Rated Power (MW) | Load (%) | SFC (g/kWh) |
| :--- | :--- | :--- | :--- |
| W-26 | 3.8 | 25 | 209 |
| W-26 | 3.8 | 50 | 193 |
| W-26 | 3.8 | 75 | 186 |
| W-26 | 3.8 | 100 | 189 |
| W-32DF | 9.3 | 25 | 205 |
| W-32DF | 9.3 | 50 | 189 |
| W-32DF | 9.3 | 75 | 180 |
| W-32DF | 9.3 | 100 | 183 |

Analysis of the curve shapes reveals distinct operational characteristics for each architecture. The W-26 demonstrates a classic U-shaped efficiency profile typical of medium-speed diesel engines, where specific fuel consumption decreases as load increases from part-load conditions until reaching an optimum point before rising slightly at full load due to increased mechanical losses and combustion temperatures. The optimal efficiency for the W-26 is observed between 50% and 75% load.

In contrast, the W-32DF exhibits a flatter efficiency curve across the medium-to-high load range. While both engines start with comparable SFC values at low loads (25%), the larger displacement of the W-32DF allows it to achieve superior thermodynamic efficiency as load increases. Notably, at 75% load, the W-32DF records an SFC of 180 g/kWh, which is 3.2% lower than the W-26's consumption of 186 g/kWh. This performance differential is driven by the higher brake mean effective pressure achievable in the larger cylinder bore and improved combustion stability at partial loads.

At full load (100%), both engines show a slight increase in SFC compared to their respective 75% load points. For the W-26, this rise is from 186 to 189 g/kWh. The W-32DF shows a similar trend, increasing from 180 to 183 g/kWh. This behavior confirms that both engines operate within safe thermal limits even at maximum rated power, though efficiency penalties are inherent to peak combustion chamber temperatures and frictional losses. As noted in the broader test context, when operated in gas mode, the W-32DF exhibits a methane slip of 3.1 g CH4/kWh, which is excluded from these diesel-mode results but indicates the engine's readiness for dual-fuel applications. The W-32DF clearly offers higher fuel economy at typical cruising loads (75%), making it the more efficient choice for long-haul operations where sustained partial-load efficiency is critical.

## Discussion

The specific fuel consumption (SFC) values presented herein represent idealized performance metrics obtained under strict Factory Acceptance Test protocols on Test Bed 2. While these figures provide a baseline for design validation, they inevitably differ from real-world in-service operation. In actual marine propulsion, factors such as variable cooling water temperatures, fluctuating ambient air density, and mechanical friction losses across different gear configurations will cause deviations from the ISO 3046 data recorded during this campaign. Furthermore, the test fuel used was a specific batch of MGO diesel; variations in cetane number, viscosity, or calorific value in field fuel can alter combustion efficiency and consequently shift SFC figures by several percentage points.

Operators must note that quoted consumption figures are strictly valid only when referenced to their specific load point and applicable standard. The relationship between load and efficiency is non-linear; as demonstrated, the W-26 engine achieves its peak efficiency of 186 g/kWh at 75% load, whereas performance degrades slightly at full power due to increased pumping losses and combustion turbulence. Similarly, the W-32DF exhibits a comparable trend in diesel mode, reaching an SFC of 180 g/kWh at 75% load before rising marginally to 183 g/kWh at 100%.

A key differentiator for the dual-fuel W-32DF model is its operational flexibility. When tested in MGO diesel mode, the W-32DF demonstrates superior mid-range efficiency compared to the W-26. At 75% load, the W-32DF consumes 180 g/kWh, which is 3.2% less fuel per kWh than the W-26's 186 g/kWh at the same operating point. This advantage is particularly relevant for vessels utilizing high-speed cruising speeds where engines typically operate in this efficiency window. It is important to distinguish these diesel-mode results from gas mode; while the dual-fuel capability offers environmental benefits, the W-32DF exhibited a methane slip of 3.1 g CH4/kWh when operating on LNG. Therefore, comparative fuel economy claims must always specify whether the engine is running on pure diesel, blended modes, or natural gas, and strictly identify the load percentage against which the data is measured.

## Conclusions and distribution

The factory acceptance tests on Test Bed 2 confirm that both the W-26 (3.8 MW) and W-32DF (9.3 MW) engines meet their design targets for specific fuel consumption when operating in diesel mode with MGO fuel under ISO 3046 conditions. The W-32DF demonstrates superior thermal efficiency across the mid-to-high load range; notably, at 75% load, it achieves a specific fuel consumption of 180 g/kWh, representing a 3.2% improvement over the W-26's 186 g/kWh. While the W-32DF operates in dual-fuel capability, this report validates its baseline performance using MGO. Additionally, preliminary emissions testing indicates a methane slip of 3.1 g CH4/kWh when the unit is switched to gas mode. These figures are considered conservative estimates suitable for initial project planning but should not replace actual sea trials where ambient conditions will vary.

This report is distributed to the Marine Sales division for customer proposal support, the Production Planning department for capacity forecasting, and the R&D Quality Assurance team for final validation before Type Approval submission.

**Distribution List:**
*   Petri Salo (Author)
*   Jukka Virtanen, Head of Marine Sales
*   Anni Koskinen, Production Planning Manager

---
SYNTHETIC - Wartsilli test corpus | job P07 | model qwen3.5:9b
