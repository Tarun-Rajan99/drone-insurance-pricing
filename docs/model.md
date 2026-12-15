# Model guide

## Excel reference

The [source workbook](../excel/drone_rating_model.xlsm) is the reference for the base model. It is included in its original `.xlsm` format under a neutral filename. The Python implementation runs independently of Excel and does not execute workbook macros.

| Excel reference | Python calculation |
| --- | --- |
| `Parameters!C7:C8` and `Parameters!B16:C19` | Hull and liability base rates and drone weight multipliers |
| `Parameters!C11:C12` | Riebesell curve parameters |
| `Model!L22:O24` | Drone hull base rate, weight adjustment, final rate and premium |
| `Model!Q22:T24` | Liability base rate, base-layer premium, ILF and layer premium |
| `Model!H33:I36` | Detachable-camera rates and premiums |
| `Model!F42:G45` | Net and gross premiums by cover type and total |

For the supplied example, the Python base totals reconcile to the workbook's stored results: net GBP 4,042.1148970985364 and gross GBP 5,774.449852997909. This comparison uses the saved Excel values; it does not assert a fresh recalculation of the workbook or its macros. The fleet adjustments are implemented in Python and are not part of the workbook's base output.

## Inputs and outputs

A policy dictionary contains policy details, brokerage, a drone schedule and a detachable-camera schedule. Each equipment record holds its identifying inputs and calculated rating fields. Net and gross premium summaries are stored in the same dictionary.

The included names and serial numbers are fictional. Pricing parameters are explicit constants near the top of `drone_pricing.py`.

## Drone hull premium

For equipment value V, hull base rate r and weight multiplier w:

```text
final hull rate = r × w
hull premium = V × final hull rate
```

The example uses a hull base rate of 6% and multipliers of 1.0, 1.2, 1.6 and 2.5 for the four weight categories.

## Third-party liability premium

The base-layer premium is equipment value multiplied by the liability base rate (2% in the example). The liability-layer factor is the difference between Riebesell factors at the upper and lower layer boundaries:

```text
R(x) = (x / B) ^ log2(1 + z)
ILF = R(excess + limit) - R(excess)
layer premium = equipment value × liability base rate × ILF
```

The example uses B = GBP 1,000,000 and z = 0.2. A layer from zero to B has a factor of 1. Positive limits and non-negative excesses are required.

## Detachable cameras

Each camera uses the highest final hull rate among drones marked as supporting detachable cameras. A drone that cannot carry a detachable camera does not determine the camera rate. The model requires at least one compatible drone when cameras are present.

```text
camera premium = camera value × highest compatible drone hull rate
```

## Drone fleet adjustment

Rank drones by combined net hull and liability premium. Retain the full calculated premium for the highest-ranked n drones, where n is the maximum number airborne simultaneously. Charge GBP 150 net for each remaining drone. Camera premiums are unchanged in this scenario.

The fixed premium replaces the combined hull and liability premium; it is not added to it. The model does not guarantee that a fixed premium is always lower than a calculated premium.

## Camera fleet adjustment

When the number of cameras exceeds the number of drones, rank cameras by equipment value. Retain full hull premiums for the highest-value n cameras and charge GBP 50 net for each remaining camera. Otherwise, retain all original camera premiums. Drone premiums are unchanged in this scenario.

The example compares this adjustment independently and in combination with the drone fleet adjustment. It does not optimise drone-camera assignments.

## Brokerage and rounding

```text
gross premium = net premium / (1 - brokerage)
```

Brokerage must be at least zero and less than one. Internal calculations retain floating-point precision; printed comparison totals are rounded to two decimal places. There are no additional taxes, fees, minimum policy premiums or currency conversions in the model.

## Scenario outputs

The base totals remain in `net_prem` and `gross_prem`. Alternative totals are stored under `drone_fleet_adjustment`, `camera_fleet_adjustment` and `combined_fleet_adjustments`. `run_all_scenarios()` computes every scenario from a fresh base example.
