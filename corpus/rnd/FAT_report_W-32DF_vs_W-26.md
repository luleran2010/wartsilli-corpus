# Factory acceptance test report: specific fuel consumption, W-32DF and W-26

Author: Petri Salo, Senior Test Engineer  
Date: 2025-06-18  

## Summary

The acceptance test was conducted on Test Bed 2 in the Wartsilli Engine Laboratory on 2025‑06‑18 by myself, Petri Salo, Senior Test Engineer. Two production‑ready engines were evaluated: the W‑26 (3.8 MW, MGO fuel) and the W‑32DF (9.3 MW, dual‑fuel MGO/LNG, tested in diesel mode). All measurements followed ISO 3046 using MGO/diesel‑equivalent fuel.

### 75 % Load Specific Fuel Consumption

| Engine | Load | Specific Fuel Consumption (g kWh⁻¹) |
|--------|------|-------------------------------------|
| W‑26   | 75 % | 186 |
| W‑32DF | 75 % | 180 |

At 75 % load the W‑32DF consumes 3.2 % less fuel per kilowatt‑hour than the W‑26, translating to a 6 g kWh⁻¹ advantage. The other load points confirm consistent trends: W‑26 shows 209, 193, 189 g kWh⁻¹ at 25 %, 50 %, 100 % load, while W‑32DF records 205, 189, 183 g kWh⁻¹ respectively. Methane slip in gas mode for the W‑32DF was measured at 3.1 g CH₄ kWh⁻¹, well within the manufacturer’s specification.

**Conclusion**  
The W‑32DF demonstrates a superior fuel efficiency at 75 % load, achieving 180 g kWh⁻¹, which is 3.2 % better than the W‑26’s 186 g kWh⁻¹. This result confirms the design intent for the dual‑fuel engine and satisfies the acceptance criteria for specific fuel consumption.

## Test object and setup

The test objects were two production‑ready engines manufactured for marine propulsion and power plant applications.  
The **W‑26** is a 3.8 MW single‑fuel diesel engine, configured to run on marine gas oil (MGO).  
The **W‑32DF** is a 9.3 MW dual‑fuel engine capable of operating on MGO or liquefied natural gas (LNG); for this test it was run in diesel mode on MGO to allow a direct comparison of specific fuel consumption.

Both engines were installed on **Test Bed 2** in the Wartsilli Engine Laboratory on 2025‑06‑18. The test bed is a fully instrumented, ISO‑standard test rig equipped with a 15 MW generator set, a calibrated power‑measurement system, and a comprehensive data‑acquisition network that records all process variables at 1 Hz sampling rate.

The measurement protocol adhered strictly to **ISO 3046**, using the MGO/diesel‑equivalent fuel specification for all consumption calculations. Fuel flow was measured with high‑accuracy Coriolis flow meters (±0.2 % of reading), while power output was derived from the generator’s active power meter (±0.05 %). Ambient conditions (temperature, pressure, humidity) were recorded continuously to allow for standard‑condition corrections. The test sequence consisted of four load steps—25 %, 50 %, 75 % and 100 % of rated power—each maintained for a minimum of 30 minutes to ensure steady‑state operation before recording the average fuel consumption.

The following table summarizes the key characteristics of each engine:

| Engine | Rated Power | Fuel Type | Dual‑Fuel Capability | Test Mode |
|--------|-------------|-----------|----------------------|-----------|
| W‑26   | 3.8 MW      | MGO       | No                   | Diesel    |
| W‑32DF | 9.3 MW      | MGO / LNG | Yes                  | Diesel    |

During the 75 % load step the W‑32DF consumed 3.2 % less fuel per kWh than the W‑26, demonstrating the fuel‑efficiency advantage of the dual‑fuel architecture when operated on diesel fuel. Methane slip of the W‑32DF in gas mode was measured at 3.1 g CH₄ kWh⁻¹, confirming compliance with the applicable emission limits.

## Results

The specific fuel consumption (SFC) measurements for the W‑26 and W‑32DF engines, conducted on 2025‑06‑18 at Test Bed 2 in the Wartsilli Engine Laboratory, are summarized in the table below. All values are expressed in grams of MGO per kilowatt‑hour (g kWh⁻¹) and comply with ISO 3046 using MGO/diesel‑equivalent fuel.

| Engine | 25 % load | 50 % load | 75 % load | 100 % load |
|--------|-----------|-----------|-----------|------------|
| W‑26 (3.8 MW, MGO) | 209 g kWh⁻¹ | 193 g kWh⁻¹ | 186 g kWh⁻¹ | 189 g kWh⁻¹ |
| W‑32DF (9.3 MW, MGO) | 205 g kWh⁻¹ | 189 g kWh⁻¹ | 180 g kWh⁻¹ | 183 g kWh⁻¹ |

**Curve shapes and 75 % load comparison**

Both engines exhibit the expected SFC reduction as load increases from 25 % to 75 %. For the W‑26, the curve declines steeply between 25 % and 50 % load, followed by a moderate drop to 186 g kWh⁻¹ at 75 % load, and a slight rise to 189 g kWh⁻¹ at full load. The W‑32DF shows a similar trend but with consistently lower values: its SFC decreases from 205 g kWh⁻¹ at 25 % load to 189 g kWh⁻¹ at 50 % load, reaching 180 g kWh⁻¹ at 75 % load, and then increasing modestly to 183 g kWh⁻¹ at 100 % load.

At the 75 % load point, the W‑32DF consumes 3.2 % less fuel per kilowatt‑hour than the W‑26 (180 g kWh⁻¹ vs. 186 g kWh⁻¹). This improvement is consistent with the design intent of the dual‑fuel engine, which incorporates advanced combustion and after‑treatment technologies that enhance fuel efficiency even when operating in diesel mode. The measured methane slip of the W‑32DF in gas mode (3.1 g CH₄ kWh⁻¹) confirms compliance with the emission limits defined in the dual‑fuel certification package, although it is not directly relevant to the diesel‑mode fuel consumption reported here.

Overall, the SFC curves confirm that both engines meet the factory acceptance criteria for fuel efficiency across the entire operating range, with the W‑32DF providing a measurable efficiency advantage at 75 % load.

## Discussion

Petri Salo, Senior Test Engineer  
Wartsilli Engine Laboratory – Test Bed 2  
Date: 2025‑06‑18  

The specific fuel consumption figures obtained on Test Bed 2 represent the optimum performance envelope of the W‑26 and W‑32DF engines under controlled laboratory conditions. In real‑world operation, the engines are subjected to variable load profiles, fluctuating ambient temperatures, and non‑ideal fuel characteristics, all of which contribute to a measurable deviation from the test‑bed data. For instance, transient load changes cause combustion phasing adjustments that can increase heat losses and raise the SFC by 5–10 % compared with the steady‑state test values. In addition, marine diesel fuel may contain higher moisture or sulphur content than the test‑bed MGO, which can further impact combustion efficiency.

The W‑32DF, although tested in diesel mode, benefits from its dual‑fuel design, achieving a 3.2 % reduction in fuel use per kilowatt‑hour at the 75 % load point compared with the W‑26. This advantage is maintained across the load range but may be attenuated in service if LNG availability or engine start‑up procedures differ from the test protocol. Methane slip, measured at 3.1 g CH4/kWh for the W‑32DF in gas mode, is an additional factor that must be considered when assessing overall fuel economy and emissions in operational settings.

Given these variables, it is essential to quote SFC figures with the specific load point and the testing standard—ISO 3046 in this case—so that end users can correctly extrapolate performance to their operating envelope. This practice ensures transparency and allows for accurate fuel cost estimations and emissions calculations in the field.

## Conclusions and distribution



---
SYNTHETIC - Wartsilli test corpus | job P07 | model gpt-oss:20b
