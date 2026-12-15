# Drone Insurance Pricing

A Python exposure-rating model for drone fleets and detachable cameras. It calculates hull and third-party liability premiums, applies fleet adjustments and returns a breakdown of inputs, intermediate calculations and final premiums.

## Model overview

- **Drone hull cover:** equipment value multiplied by a base rate and a weight-category adjustment.
- **Third-party liability:** a base-layer premium adjusted for the selected liability limit and excess using a Riebesell curve.
- **Camera hull cover:** the highest hull rate among drones that support detachable cameras.
- **Fleet scenarios:** full premiums for the highest-ranked airborne exposures, with fixed premiums for the remaining equipment when the relevant adjustment applies.
- **Brokerage:** convert net premiums to gross premiums using `gross = net / (1 - brokerage)`.

The implementation uses only the Python standard library. Input validation covers numeric ranges, non-finite values, weight categories, camera compatibility and airborne fleet counts.

## Run the example

From the repository root:

```bash
python3 drone_pricing.py
```

The script prints the base calculations, equipment-level breakdowns and a comparison of four scenarios. The fictional example contains three drones, four cameras and a maximum of two drones airborne at once.

| Scenario | Net premium (GBP) | Gross premium (GBP) |
| --- | ---: | ---: |
| Base | 4,042.11 | 5,774.45 |
| Drone fleet adjustment | 3,392.11 | 4,845.88 |
| Camera fleet adjustment | 3,890.11 | 5,557.31 |
| Both fleet adjustments | 3,240.11 | 4,628.74 |

These figures are calculated from illustrative model parameters. They demonstrate the implementation rather than representing calibrated insurance quotes.

## Use the model

```python
from drone_pricing import (
    get_example_data,
    validate_model_data,
    calculate_drone_hull,
    calculate_drone_tpl,
    calculate_camera_hull,
    calculate_net_premiums,
    calculate_gross_premiums,
)

policy = get_example_data()
policy["brokerage"] = 0.25
validate_model_data(policy)
calculate_drone_hull(policy)
calculate_drone_tpl(policy)
calculate_camera_hull(policy)
calculate_net_premiums(policy)
calculate_gross_premiums(policy)
print(policy["gross_prem"]["total"])
```

`main()` prices the base example; `run_all_scenarios()` returns the base, individual fleet-adjustment and combined results. Calculations update the supplied policy dictionary in place, preserving the intermediate values for inspection.

## Checks

```bash
python3 -m unittest discover -s tests -v
```

The checks cover reference premiums, liability-layer factors, eligible camera rates, fleet rankings, camera-adjustment conditions, empty camera schedules and invalid inputs.

## Project guide

```text
README.md
drone_pricing.py
docs/
    model.md
tests/
    test_drone_pricing.py
```

See the [model guide](docs/model.md) for formulas, assumptions and scenario rules.

## Scope and provenance

The pricing rules and illustrative rates follow a supplied simplified rating specification. This project presents the Python implementation, validation and scenario calculations with neutral example labels. It is a deterministic rating demonstration; it does not estimate rates from claims data or model the distribution of insured losses.
