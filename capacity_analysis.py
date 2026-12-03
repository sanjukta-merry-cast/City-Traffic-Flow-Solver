
from multi_scenario_fairness import SCENARIOS

MIN_GREEN = 10
MAX_GREEN = 60
YELLOW_TIME = 3
ALL_RED_TIME = 1
SERVICE_RATE = 1
GREEN_APPROACHES = 2


def calculate_capacity(green_seconds):

    cycle_time = (
        2 * green_seconds
        + 2 * (YELLOW_TIME + ALL_RED_TIME)
    )

    total_departures = (
        SERVICE_RATE
        * GREEN_APPROACHES
        * 2
        * green_seconds
    )

    capacity_per_second = total_departures / cycle_time

    return capacity_per_second * 60


def analyze_scenario(name, rates):

    total_arrivals = sum(rates.values())

    minimum_green_capacity = calculate_capacity(MIN_GREEN)
    maximum_green_capacity = calculate_capacity(MAX_GREEN)

    minimum_utilization = (
        total_arrivals / minimum_green_capacity * 100
    )

    maximum_utilization = (
        total_arrivals / maximum_green_capacity * 100
    )

    print("\n" + "=" * 65)
    print("SCENARIO:", name)
    print("=" * 65)

    print("\nArrival rates:")

    for direction, rate in rates.items():
        print(f"{direction}: {rate} vehicles/minute")

    print("\nTotal arrival rate:", total_arrivals, "vehicles/minute")

    print(
        "Capacity at minimum green:",
        round(minimum_green_capacity, 2),
        "vehicles/minute"
    )

    print(
        "Capacity at maximum green:",
        round(maximum_green_capacity, 2),
        "vehicles/minute"
    )

    print(
        "Utilization at minimum-green capacity:",
        round(minimum_utilization, 2), "%"
    )

    print(
        "Utilization at maximum-green capacity:",
        round(maximum_utilization, 2), "%"
    )

    if total_arrivals > maximum_green_capacity:
        status = "OVER CAPACITY EVEN AT MAXIMUM GREEN"

    elif total_arrivals > minimum_green_capacity:
        status = "REQUIRES LONGER GREEN ALLOCATION"

    else:
        status = "WITHIN THEORETICAL CAPACITY RANGE"

    print("\nCapacity assessment:", status)


def main():

    print("=" * 65)
    print("       CORRECTED INTERSECTION CAPACITY ANALYSIS")
    print("=" * 65)

    print("\nAssumptions:")
    print("- One vehicle departs per second per green approach.")
    print("- Two approaches receive green simultaneously.")
    print("- Both phases have equal green duration for this estimate.")
    print("- Each phase has a 3-second yellow and 1-second all-red.")

    for name, rates in SCENARIOS.items():
        analyze_scenario(name, rates)


if __name__ == "__main__":
    main()
