"""
Exposure Rating Model for UAVs.
Calculate insurance premiums for drones and detachable cameras.

Terminology:
    Premium: The amount charged for insurance.
    Hull: Cover for physical damage to the insured drone or camera.
    TPL: Third-party liability, covering injury or damage caused to others.
    Excess: The loss amount above which the liability layer starts paying.
    Limit: The maximum amount payable by that liability layer.
    ILF: Increased Limit Factor. This model subtracts Riebesell factors at the upper and lower coverage boundaries to calculate the factor.
"""

# ----------------------------------------------------------------------
# Imports
# ----------------------------------------------------------------------

import math

# ----------------------------------------------------------------------
# Pricing parameters
# ----------------------------------------------------------------------

# Base Rates
hull_base_rate = 0.06
liability_base_rate = 0.02

# ILF - Riebesell curve parameters
base_limit = 1_000_000
z = 0.2

# Hull rate multipliers by drone weight
weight_adjustments = {
    "0 - 5kg": 1.0,
    "5 - 10kg": 1.2,
    "10 - 20kg": 1.6,
    "> 20kg": 2.5,
}

# Drone fleet adjustment: fixed premium for remaining drones
fixed_drone_premium = 150

# Camera fleet adjustment: fixed premium for remaining cameras
fixed_camera_premium = 50


# ----------------------------------------------------------------------
# Example input data
# ----------------------------------------------------------------------

def get_example_data():
    """
    Return an example data structure containing the inputs and placeholder outputs for the drone pricing model.
    """
    example_data = {
        "insured": "Example UAV Operator",
        "underwriter": "Example Underwriter",
        "broker": "Example Broker",
        "brokerage": 0.3,
        "max_drones_in_air": 2,
        "drones": [
            {
                "serial_number": "UAV-001",
                "value": 10_000,
                "weight": "0 - 5kg",
                "has_detachable_camera": True,
                "tpl_limit": 1_000_000,
                "tpl_excess": 0,
                "hull_base_rate": None,
                "hull_weight_adjustment": None,
                "hull_final_rate": None,
                "hull_premium": None,
                "tpl_base_rate": None,
                "tpl_base_layer_premium": None,
                "tpl_ilf": None,
                "tpl_layer_premium": None
            },
            {
                "serial_number": "UAV-002",
                "value": 12_000,
                "weight": "10 - 20kg",
                "has_detachable_camera": False,
                "tpl_limit": 4_000_000,
                "tpl_excess": 1_000_000,
                "hull_base_rate": None,
                "hull_weight_adjustment": None,
                "hull_final_rate": None,
                "hull_premium": None,
                "tpl_base_rate": None,
                "tpl_base_layer_premium": None,
                "tpl_ilf": None,
                "tpl_layer_premium": None
            },
            {
                "serial_number": "UAV-003",
                "value": 15_000,
                "weight": "5 - 10kg",
                "has_detachable_camera": True,
                "tpl_limit": 5_000_000,
                "tpl_excess": 5_000_000,
                "hull_base_rate": None,
                "hull_weight_adjustment": None,
                "hull_final_rate": None,
                "hull_premium": None,
                "tpl_base_rate": None,
                "tpl_base_layer_premium": None,
                "tpl_ilf": None,
                "tpl_layer_premium": None
            }
        ],
        "detachable_cameras": [
            {
                "serial_number": "CAM-001",
                "value": 5_000,
                "hull_rate": None,
                "hull_premium": None
            },
            {
                "serial_number": "CAM-002",
                "value": 2_500,
                "hull_rate": None,
                "hull_premium": None
            },
            {
                "serial_number": "CAM-003",
                "value": 1_500,
                "hull_rate": None,
                "hull_premium": None
            },
            {
                "serial_number": "CAM-004",
                "value": 2_000,
                "hull_rate": None,
                "hull_premium": None
            }

        ],
        "net_prem": {
            "drones_hull": None,
            "drones_tpl": None,
            "cameras_hull": None,
            "total": None
        },
        "gross_prem": {
            "drones_hull": None,
            "drones_tpl": None,
            "cameras_hull": None,
            "total": None
        }
    }

    return example_data


# ----------------------------------------------------------------------
# Input validation
# ----------------------------------------------------------------------

def validate_number(value, name, minimum=0, allow_minimum=True):
    """
    Check value is a finite number within the permitted range.
    """
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number.")

    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite.")

    if allow_minimum:
        if value < minimum:
            raise ValueError(f"{name} must be at least {minimum}.")
    elif value <= minimum:
        raise ValueError(f"{name} must be greater than {minimum}.")


def validate_text(value, name):
    """
    Check that a value is a nonempty string.
    """
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must contain text.")


def validate_model_data(model_data):
    """
    Validate pricing parameters and required policy inputs.
    Require positive equipment values and TPL limits and at least one drone.
    """
    if not isinstance(model_data, dict):
        raise ValueError("model_data must be a dictionary.")

    # Pricing parameters
    validate_number(hull_base_rate, "Hull base rate")
    validate_number(liability_base_rate, "Liability base rate")
    validate_number(base_limit, "Base limit", allow_minimum=False)
    validate_number(z, "Riebesell z", allow_minimum=False)

    for weight, adjustment in weight_adjustments.items():
        validate_number(
            adjustment,
            f"Weight adjustment for {weight}",
            allow_minimum=False,
        )

    # Policy inputs
    for field in ("insured", "underwriter", "broker"):
        validate_text(model_data.get(field), field)

    brokerage = model_data.get("brokerage")
    validate_number(brokerage, "Brokerage")

    if brokerage >= 1:
        raise ValueError("Brokerage must be less than 1.")

    drones = model_data.get("drones")
    cameras = model_data.get("detachable_cameras")

    if not isinstance(drones, list) or not drones:
        raise ValueError("drones must be a nonempty list.")

    if not isinstance(cameras, list):
        raise ValueError("detachable_cameras must be a list.")

    # Drone inputs
    for position, drone in enumerate(drones, start=1):
        name = f"Drone {position}"

        if not isinstance(drone, dict):
            raise ValueError(f"{name} must be a dictionary.")

        validate_text(drone.get("serial_number"), f"{name} serial number")
        validate_number(
            drone.get("value"), f"{name} value", allow_minimum=False
        )

        weight = drone.get("weight")
        validate_text(weight, f"{name} weight")

        if weight not in weight_adjustments:
            raise ValueError(f"{name} has an unsupported weight category.")

        if not isinstance(drone.get("has_detachable_camera"), bool):
            raise ValueError(
                f"{name} has_detachable_camera must be True or False."
            )

        validate_number(
            drone.get("tpl_limit"),
            f"{name} TPL limit",
            allow_minimum=False,
        )
        validate_number(drone.get("tpl_excess"), f"{name} TPL excess")

    # Camera inputs
    for position, camera in enumerate(cameras, start=1):
        name = f"Camera {position}"

        if not isinstance(camera, dict):
            raise ValueError(f"{name} must be a dictionary.")

        validate_text(camera.get("serial_number"), f"{name} serial number")
        validate_number(
            camera.get("value"), f"{name} value", allow_minimum=False
        )

    if cameras and not any(
        drone["has_detachable_camera"] for drone in drones
    ):
        raise ValueError(
            "At least one drone must support detachable cameras when cameras are present."
        )


def validate_airborne_count(model_data):
    """
    Check the airborne count when an extension is requested.
    """
    n = model_data.get("max_drones_in_air")
    if isinstance(n, bool) or not isinstance(n, int):
        raise ValueError("max_drones_in_air must be an integer.")
    if not 1 <= n <= len(model_data["drones"]):
        raise ValueError(
            "max_drones_in_air must be between 1 and the number of drones."
        )


# ----------------------------------------------------------------------
# Base model: pricing calculations
# ----------------------------------------------------------------------

def riebesell(base_limit, z, x):
    """
    Return the Riebesell factor used in the ILF calculation.
    """
    return (x / base_limit) ** math.log2(1 + z)

def calculate_drone_hull(model_data):
    """
    Calculate and store each drone's hull base rate, weight adjustment, final rate and premium.
    """
    for drone in model_data["drones"]:
        drone["hull_base_rate"] = hull_base_rate

        drone["hull_weight_adjustment"] = (
            weight_adjustments[drone["weight"]]
        )

        drone["hull_final_rate"] = (
            drone["hull_base_rate"] * drone["hull_weight_adjustment"]
        )

        drone["hull_premium"] = (
            drone["value"] * drone["hull_final_rate"]
        )

def calculate_drone_tpl(model_data):
    """
    Calculate and store each drone's TPL base rate, base layer premium, ILF and layer premium.
    """
    for drone in model_data["drones"]:
        drone["tpl_base_rate"] = liability_base_rate

        drone["tpl_base_layer_premium"] = (
            drone["value"] * drone["tpl_base_rate"]
        )

        top_factor = riebesell(
            base_limit,
            z,
            drone["tpl_excess"] + drone["tpl_limit"],
        )

        bottom_factor = riebesell(
            base_limit,
            z,
            drone["tpl_excess"],
        )

        drone["tpl_ilf"] = top_factor - bottom_factor

        drone["tpl_layer_premium"] = (
            drone["tpl_base_layer_premium"] * drone["tpl_ilf"]
        )

def calculate_camera_hull(model_data):
    """
    Calculate and store each camera's hull rate and premium.
    """
    if not model_data["detachable_cameras"]:
        return

    eligible_rates = [
        drone["hull_final_rate"]
        for drone in model_data["drones"]
        if drone["has_detachable_camera"]
    ]

    camera_rate = max(eligible_rates)

    for camera in model_data["detachable_cameras"]:
        camera["hull_rate"] = camera_rate
        camera["hull_premium"] = camera["value"] * camera_rate

# ----------------------------------------------------------------------
# Base model: premium summaries
# ----------------------------------------------------------------------

def calculate_net_premiums(model_data):
    """
    Calculate and store net premiums by cover type and total.
    """
    net = model_data["net_prem"]

    net["drones_hull"] = sum(
        drone["hull_premium"]
        for drone in model_data["drones"]
    )

    net["drones_tpl"] = sum(
        drone["tpl_layer_premium"]
        for drone in model_data["drones"]
    )

    net["cameras_hull"] = sum(
        camera["hull_premium"]
        for camera in model_data["detachable_cameras"]
    )

    net["total"] = (
        net["drones_hull"]
        + net["drones_tpl"]
        + net["cameras_hull"]
    )

def calculate_gross_premiums(model_data):
    """
    Calculate and store gross premiums by cover type and total.
    """
    brokerage = model_data["brokerage"]
    gross = model_data["gross_prem"]

    for category in ("drones_hull", "drones_tpl", "cameras_hull"):
        gross[category] = (
            model_data["net_prem"][category] / (1 - brokerage)
        )

    gross["total"] = (
        gross["drones_hull"]
        + gross["drones_tpl"]
        + gross["cameras_hull"]
    )


# ----------------------------------------------------------------------
# Drone fleet adjustment: adjusted drone premiums
# ----------------------------------------------------------------------

def calculate_drone_fleet_adjustment(model_data):
    """
    Ranking and the fixed premium use combined net hull and TPL cover.
    Calculate adjusted drone premiums and store totals in drone_fleet_adjustment.
    net_prem and gross_prem retain base totals.
    """
    validate_airborne_count(model_data)
    validate_number(fixed_drone_premium, "Fixed drone premium")

    for drone in model_data["drones"]:
        drone["combined_net_premium"] = (
            drone["hull_premium"] + drone["tpl_layer_premium"]
        )

    ranked_drones = sorted(
        model_data["drones"],
        key=lambda drone: drone["combined_net_premium"],
        reverse=True,
    )

    n = model_data["max_drones_in_air"]

    for position, drone in enumerate(ranked_drones):
        if position < n:
            drone["adjusted_net_premium"] = drone["combined_net_premium"]
        else:
            drone["adjusted_net_premium"] = fixed_drone_premium

    drones_net = sum(
        drone["adjusted_net_premium"]
        for drone in model_data["drones"]
    )

    cameras_net = model_data["net_prem"]["cameras_hull"]
    total_net = drones_net + cameras_net

    model_data["drone_fleet_adjustment"] = {
        "drones_net": drones_net,
        "cameras_net": cameras_net,
        "total_net": total_net,
        "total_gross": total_net / (1 - model_data["brokerage"]),
    }


# ----------------------------------------------------------------------
# Camera fleet adjustment: adjusted camera premiums
# ----------------------------------------------------------------------

def calculate_camera_fleet_adjustment(model_data):
    """
    Calculate adjusted camera premiums and store totals in camera_fleet_adjustment.
    net_prem and gross_prem retain base totals.
    """
    validate_airborne_count(model_data)
    validate_number(fixed_camera_premium, "Fixed camera premium")
    
    cameras = model_data["detachable_cameras"]

    ranked_cameras = sorted(
        cameras,
        key=lambda camera: camera["value"],
        reverse=True,
    )

    n = model_data["max_drones_in_air"]
    apply_adjustment = len(cameras) > len(model_data["drones"])

    for position, camera in enumerate(ranked_cameras):
        if apply_adjustment and position >= n:
            camera["adjusted_hull_premium"] = fixed_camera_premium
        else:
            camera["adjusted_hull_premium"] = camera["hull_premium"]

    cameras_net = sum(camera["adjusted_hull_premium"] for camera in cameras)
    drones_net = (
        model_data["net_prem"]["drones_hull"]
        + model_data["net_prem"]["drones_tpl"]
    )
    total_net = drones_net + cameras_net

    model_data["camera_fleet_adjustment"] = {
        "drones_net": drones_net,
        "cameras_net": cameras_net,
        "total_net": total_net,
        "total_gross": total_net / (1 - model_data["brokerage"]),
    }


# ----------------------------------------------------------------------
# Run the base model and fleet scenarios
# ----------------------------------------------------------------------

def main():
    """
    Calculate drone and camera premiums and return the inputs, intermediate values and final results.
    """
    model_data = get_example_data()
    validate_model_data(model_data)

    calculate_drone_hull(model_data)
    calculate_drone_tpl(model_data)
    calculate_camera_hull(model_data)
    calculate_net_premiums(model_data)
    calculate_gross_premiums(model_data)

    return model_data


def run_drone_fleet_scenario():
    """
    Calculate Drone fleet adjustment premiums and return all results.
    """
    model_data = main()
    calculate_drone_fleet_adjustment(model_data)

    return model_data


def run_camera_fleet_scenario():
    """
    Calculate Camera fleet adjustment premiums and return all results.
    """
    model_data = main()
    calculate_camera_fleet_adjustment(model_data)

    return model_data


def run_all_scenarios():
    """
    Store base, individual fleet-adjustment, and combined results together.
    """
    model_data = main()
    calculate_drone_fleet_adjustment(model_data)
    calculate_camera_fleet_adjustment(model_data)

    drones_net = model_data["drone_fleet_adjustment"]["drones_net"]
    cameras_net = model_data["camera_fleet_adjustment"]["cameras_net"]
    total_net = drones_net + cameras_net
    model_data["combined_fleet_adjustments"] = {
        "drones_net": drones_net,
        "cameras_net": cameras_net,
        "total_net": total_net,
        "total_gross": total_net / (1 - model_data["brokerage"]),
    }
    return model_data


# ----------------------------------------------------------------------
# Display results
# ----------------------------------------------------------------------

# Run and display results only when this file is executed directly, not imported.
if __name__ == "__main__":
    from pprint import pprint

    base_results = main()
    print("Base model results")
    pprint(base_results, sort_dicts=False)

    results = run_all_scenarios()
    print("\nFleet scenario results")
    pprint(results, sort_dicts=False)

    print("\nPremium comparison (GBP)")
    print(f"{'Scenario':<26} {'Net':>12} {'Gross':>12}")
    print(f"{'Base':<26} {results['net_prem']['total']:>12,.2f} "
          f"{results['gross_prem']['total']:>12,.2f}")
    for label, key in (
        ("Drone adjustment only", "drone_fleet_adjustment"),
        ("Camera adjustment only", "camera_fleet_adjustment"),
        ("Both adjustments", "combined_fleet_adjustments"),
    ):
        scenario = results[key]
        print(f"{label:<26} {scenario['total_net']:>12,.2f} "
              f"{scenario['total_gross']:>12,.2f}")
