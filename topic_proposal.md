# KON 307E Term Project: Topic Proposal

**Title:** Modelling and Closed-Loop Temperature Control of a Liquid-Cooled Electric Vehicle Battery Pack

**Team:** [names and student numbers, 5 to 6 people]

## System

A lithium-ion battery pack heats up while the vehicle is driven or charged. A pump circulates coolant through a cold plate to keep the pack near 30 °C. The refrigerant loop is not modelled. The coolant is assumed to arrive at a given inlet temperature.

| Role | Variable |
|---|---|
| Controlled output | Battery temperature `Tb` (measured) |
| Control input | Coolant mass flow command `mdot`, limited by the pump |
| Disturbances | Battery current `I`, coolant inlet temperature `Tin` |

## Model

1. Heat generation, Joule and entropic terms [1], [2]: `Q = I^2 R + I T dU/dT`
2. Battery energy balance [1], [2]: `mb cb dTb/dt = Q - UA (Tb - Tc)`
3. Coolant balance (our lumped dynamic form): `mc cc dTc/dt = UA (Tb - Tc) - 2 mdot cc (Tc - Tin)`
4. Battery-to-coolant conductance `UA`. Published pack data for 10 and 20 L/min [3] give a nearly constant value (about 280 W/K, our estimate), so flow acts mainly through coolant heat transport.

The model is nonlinear because `mdot` multiplies temperature. It will be linearized at an operating point to obtain `G(s) = dTb(s)/dmdot(s)`.

## Preliminary performance specifications

| Quantity | Target |
|---|---|
| Set point | 30 °C |
| Settling time (35 to 30 °C, ±0.5 °C band) | 900 s or less |
| Undershoot below set point | 1 °C or less |
| Steady-state error | 0.1 °C or less |
| Peak deviation, current step 100 to 120 A | 1 °C or less |

## Work plan against the project requirements

| Requirement | Plan |
|---|---|
| Transfer function and analysis | Linearization, Bode, root locus, Nyquist, stability margins, open and closed loop |
| Simscape | Thermal masses, constant thermal resistance (1/UA), heat sources; battery circuit with a resistance |
| MATLAB Function block | Heat generation, coolant heat transport, heat-to-flow inversion |
| Closed-loop control | PI on heat with flow inversion and current feedforward, saturation and anti-windup; plain PI as baseline |
| Parameter uncertainty | `R`, `mb`, `UA` changed by ±10% |
| Disturbances | Steps in current (heat load) and in `Tin` |
| Measurement noise | Gaussian noise on the temperature sensor, with filtering comparison |

## Candidate references

[1] K. Nam and C. Ahn, "Energy-Efficient Battery Thermal Management in Electric Vehicles Using Artificial-Neural-Network-Based Model Predictive Control," *World Electric Vehicle Journal*, vol. 16, no. 5, p. 279, May 2025, doi: 10.3390/wevj16050279.

[2] M. Misznéder, U. Rengstl, M. Hopp-Hirschler, and U. Nieken, "Centralized Nonlinear Model Predictive Control for Energy Efficient Thermal Management in Battery Electric Vehicles," *World Electric Vehicle Journal*, vol. 17, no. 5, p. 238, Apr. 2026, doi: 10.3390/wevj17050238.

[3] N. Dai and J. Long, "Research on fast-charging battery thermal management system based on refrigerant direct cooling," *Scientific Reports*, vol. 13, no. 1, Jul. 2023, doi: 10.1038/s41598-023-38330-3.

*AI use: Claude (Anthropic), Opus 5.5, was used for topic selection, literature search, a preliminary feasibility simulation and drafting this proposal.*
