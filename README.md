# Drone Insurance Pricing — Excel to Python

A Python translation of an existing **Excel-based insurance rating model** for drones and detachable cameras. It reproduces the workbook's calculations and intermediate values, with additional scenarios for fleets where only a limited number of drones are airborne at once.

The [source Excel workbook](excel/drone_rating_model.xlsm) is included for comparison. The implementation uses only the Python standard library.

## Model overview

- **Drone hull cover:** equipment value multiplied by a base rate and a weight-category adjustment.
- **Third-party liability:** a base-layer premium adjusted for the selected limit and excess using a Riebesell curve.
- **Camera hull cover:** the highest hull rate among drones that support detachable cameras.
- **Brokerage:** convert net premiums to gross premiums using `gross = net / (1 - brokerage)`.

Inputs, intermediate calculations and final premiums are stored together in a structured dictionary, so the pricing calculation can be followed from start to finish.

## Fleet scenarios

- **Drone adjustment:** retain full premiums for the highest-premium n drones and charge a fixed GBP 150 for each remaining drone.
- **Camera adjustment:** when cameras outnumber drones, retain full premiums for the n highest-value cameras and charge GBP 50 for each remaining camera.

Here, n is the maximum number of drones airborne simultaneously. The scenarios can be applied individually or together.

## Example results

The example contains three drones, four cameras and a maximum of two drones airborne at once.

| Scenario | Net premium (GBP) | Gross premium (GBP) |
| --- | ---: | ---: |
| Base | 4,042.11 | 5,774.45 |
| Drone adjustment | 3,392.11 | 4,845.88 |
| Camera adjustment | 3,890.11 | 5,557.31 |
| Both adjustments | 3,240.11 | 4,628.74 |

The base calculations match the workbook's saved results. To display the example breakdown and scenario comparison:

```bash
python3 drone_pricing.py
```

## Project files

- [Source Excel workbook](excel/drone_rating_model.xlsm)
- [Python implementation](drone_pricing.py)
- [Model formulas and Excel references](docs/model.md)
