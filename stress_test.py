
from traffic_simulation import TrafficSimulation
from traffic_signal_controller import TrafficSignalController


SIMULATION_DURATION = 3600
FIXED_GREEN_TIME = 30
YELLOW_TIME = 3
ALL_RED_TIME = 1

SEEDS = range(42, 47)

SCENARIOS = {
    "BALANCED TRAFFIC": {
        "N": 10,
        "S": 10,
        "E": 10,
        "W": 10
    },
    "UNEQUAL TRAFFIC": {
        "N": 30,
        "S": 8,
        "E": 8,
        "W": 8
    },
    "HEAVY TRAFFIC": {
        "N": 25,
        "S": 25,
        "E": 25,
        "W": 25
    }
}


def run_simulation(strategy, rates, seed):
    simulation = TrafficSimulation(
        arrival_rates=rates,
        seed=seed,
        service_rate=1
    )

    controller = (
        TrafficSignalController()
        if strategy == "intelligent"
        else None
    )

    elapsed = 0
    queue_sum = 0
    max_queue = 0

    current_phase = "NORTH_SOUTH"
    phase_time = 0
    transition_time = 0
    in_transition = False

    while elapsed < SIMULATION_DURATION:

        if not in_transition and phase_time == 0:

            if strategy == "intelligent":
                decision = controller.select_phase(
                    simulation.get_traffic_data()
                )

                current_phase = decision["phase"]
                phase_time = decision["green_duration"]

            else:
                phase_time = FIXED_GREEN_TIME

        if in_transition:
            green_directions = set()
            transition_time -= 1

            if transition_time == 0:
                in_transition = False

                if strategy == "fixed":
                    current_phase = (
                        "EAST_WEST"
                        if current_phase == "NORTH_SOUTH"
                        else "NORTH_SOUTH"
                    )

        else:
            green_directions = (
                {"N", "S"}
                if current_phase == "NORTH_SOUTH"
                else {"E", "W"}
            )

            phase_time -= 1

            if phase_time == 0:
                in_transition = True
                transition_time = YELLOW_TIME + ALL_RED_TIME

        simulation.step(green_directions)
        elapsed += 1

        queues = [
            len(road["queue"])
            for road in simulation.roads.values()
        ]

        queue_sum += sum(queues)
        max_queue = max(max_queue, max(queues))

    total_arrived = sum(
        road["total_arrived"]
        for road in simulation.roads.values()
    )

    total_departed = sum(
        road["total_departed"]
        for road in simulation.roads.values()
    )

    completed_wait = sum(
        road["total_waiting"]
        for road in simulation.roads.values()
    )

    remaining_wait = sum(
        sum(
            simulation.time - arrival_time
            for arrival_time in road["queue"]
        )
        for road in simulation.roads.values()
    )

    average_wait = (
        (completed_wait + remaining_wait) / total_arrived
        if total_arrived else 0
    )

    return {
        "arrived": total_arrived,
        "departed": total_departed,
        "remaining": total_arrived - total_departed,
        "average_wait": average_wait,
        "average_queue": queue_sum / (
            SIMULATION_DURATION * 4
        ),
        "maximum_queue": max_queue
    }


def mean(results, metric):
    return sum(
        result[metric] for result in results
    ) / len(results)


def run_scenario(name, rates):
    fixed_results = []
    intelligent_results = []

    print("\n" + "=" * 60)
    print(name)
    print("Arrival rates:", rates)
    print("=" * 60)

    for seed in SEEDS:
        fixed = run_simulation("fixed", rates, seed)
        intelligent = run_simulation("intelligent", rates, seed)

        fixed_results.append(fixed)
        intelligent_results.append(intelligent)

        improvement = (
            (fixed["average_wait"] - intelligent["average_wait"])
            / fixed["average_wait"] * 100
            if fixed["average_wait"] > 0 else 0
        )

        print(
            f"Seed {seed}: "
            f"Fixed wait = {fixed['average_wait']:.2f}s | "
            f"Intelligent wait = {intelligent['average_wait']:.2f}s | "
            f"Improvement = {improvement:.2f}%"
        )

    print("\nAVERAGE RESULTS")

    metrics = [
        ("arrived", "Vehicles arrived"),
        ("departed", "Vehicles departed"),
        ("remaining", "Vehicles remaining"),
        ("average_wait", "Average waiting time (seconds)"),
        ("average_queue", "Average queue per approach"),
        ("maximum_queue", "Maximum queue on one approach")
    ]

    for key, label in metrics:
        print(f"\n{label}")
        print(f"  Fixed-time:  {mean(fixed_results, key):.2f}")
        print(f"  Intelligent: {mean(intelligent_results, key):.2f}")

    wins = sum(
        intelligent["average_wait"] < fixed["average_wait"]
        for fixed, intelligent in zip(
            fixed_results, intelligent_results
        )
    )

    fixed_wait = mean(fixed_results, "average_wait")
    intelligent_wait = mean(intelligent_results, "average_wait")

    improvement = (
        (fixed_wait - intelligent_wait) / fixed_wait * 100
        if fixed_wait > 0 else 0
    )

    print("\nSCENARIO SUMMARY")
    print(f"Intelligent controller wins: {wins}/5 runs")
    print(f"Average waiting-time improvement: {improvement:.2f}%")


def main():
    print("\nCITY TRAFFIC FLOW SOLVER")
    print("TRAFFIC STRESS TEST")
    print("5 random seeds per scenario")
    print("Each experiment simulates one hour")
    print("Arrival rates are vehicles per minute")

    for name, rates in SCENARIOS.items():
        run_scenario(name, rates)

    print("\n" + "=" * 60)
    print("ALL STRESS TESTS COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()
