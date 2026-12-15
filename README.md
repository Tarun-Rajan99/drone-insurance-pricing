# Drone Insurance Pricing — Excel to Python

I translated an existing **Excel-based drone insurance rating model into Python**, reproducing its formulas, intermediate calculations and premium summaries. The project demonstrates how I took spreadsheet-based business logic and organised it into clear Python functions.

## Starting point

The [Excel workbook](excel/drone_rating_model.xlsm) contains a simplified rating model for drones and detachable cameras. It provides the example inputs, rating parameters and formulas used as the reference for the Python translation.

## What I did

- Traced the spreadsheet formulas and their dependencies, from equipment values and rating factors through to the final premiums.
- Translated the calculations into Python functions for drone hull cover, liability cover, cameras and premium summaries.
- Stored inputs, intermediate values and outputs in one structured dictionary, making each calculation easy to follow.
- Added input validation and two fleet-pricing scenarios based on the maximum number of drones airborne at once.
- Reconciled the Python base calculations against the workbook's saved results.

The implementation uses only the Python standard library.

## How the model works

- **Drone hull cover:** equipment value multiplied by a base rate and a weight-category adjustment.
- **Third-party liability:** a base-layer premium adjusted for the selected liability limit and excess using a Riebesell curve.
- **Camera hull cover:** the highest hull rate among drones that support detachable cameras.
- **Fleet scenarios:** full premiums for the highest-ranked airborne exposures, with fixed premiums for the remaining equipment when the relevant adjustment applies.
- **Brokerage:** convert net premiums to gross premiums using `gross = net / (1 - brokerage)`.

## Outcome

The Python implementation reproduces the workbook's base calculations and adds separate drone, camera and combined fleet scenarios. Intermediate results are retained alongside the inputs, allowing the spreadsheet and Python calculations to be compared directly.

## Project files

- [Source Excel workbook](excel/drone_rating_model.xlsm)
- [Python translation](drone_pricing.py)
- [Calculation details and Excel references](docs/model.md)
