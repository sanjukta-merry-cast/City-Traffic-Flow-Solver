

from traffic_simulation import TrafficSimulation
from traffic_signal_controller import TrafficSignalController


SIMULATION_DURATION = 3600
FIXED_GREEN_TIME = 30
YELLOW_TIME = 3
ALL_RED_TIME = 1

SEEDS = range(42, 52)

ARRIVAL_RATES = {
    "N": 12,
    "S": 10,
    "E": 8,
    "W": 7
}


def collect_metrics(simulation, queue_sum, max_queue):
    total_arrived = sum(
        road["total_arrived"]
        for road in simulation.roads.values()
    )

    total_departed = sum(
        road["total_departed"]
        for road in simulation.roads.values()
    )

    total_waiting = sum(
        road["total_waiting"]
        for road in simulation.roads.values()
    )

    remaining_waiting = sum(
        sum(
            simulation.time - arrival_time
            for arrival_time in road["queue"]
        )
        for road in simulation.roads.values()
    )

    remaining = sum(
        len(road["queue"])
        for road in simulation.roads.values()
    )

    average_wait = (
        (total_waiting + remaining_waiting) / total_arrived
        if total_arrived else 0
    )

    average_queue = (
        queue_sum / (SIMULATION_DURATION * 4)
    )

    return {
        "arrived": total_arrived,
        "departed": total_departed,
        "remaining": remaining,
        "average_wait": average_wait,
        "average_queue": average_queue,
        "maximum_queue": max_queue
    }


def run_benchmark(strategy, seed):
    simulation = TrafficSimulation(
        arrival_rates=ARRIVAL_RATES,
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

    return collect_metrics(
        simulation,
        queue_sum,
        max_queue
    )


def average(results, metric):
    return sum(
        result[metric] for result in results
    ) / len(results)


def main():
    fixed_runs = []
    intelligent_runs = []

    print("\nCITY TRAFFIC FLOW SOLVER")
    print("10-Run Performance Benchmark")
    print("Simulation duration per run: 1 hour")

    for seed in SEEDS:
        fixed = run_benchmark("fixed", seed)
        intelligent = run_benchmark("intelligent", seed)

        fixed_runs.append(fixed)
        intelligent_runs.append(intelligent)

        improvement = (
            (fixed["average_wait"] - intelligent["average_wait"])
            / fixed["average_wait"] * 100
            if fixed["average_wait"] > 0 else 0
        )

        print(
            f"\nSeed {seed}: "
            f"Fixed wait = {fixed['average_wait']:.2f}s, "
            f"Intelligent wait = {intelligent['average_wait']:.2f}s, "
            f"Improvement = {improvement:.2f}%"
        )

    print("\n" + "=" * 55)
    print("AVERAGE RESULTS ACROSS 10 RUNS")
    print("=" * 55)

    metrics = [
        ("arrived", "Vehicles arrived"),
        ("departed", "Vehicles departed"),
        ("remaining", "Vehicles remaining"),
        ("average_wait", "Average waiting time (seconds)"),
        ("average_queue", "Average queue per approach"),
        ("maximum_queue", "Maximum queue on one approach")
    ]

    for key, label in metrics:
        fixed_avg = average(fixed_runs, key)
        intelligent_avg = average(intelligent_runs, key)

        print(f"\n{label}")
        print(f"  Fixed-time:   {fixed_avg:.2f}")
        print(f"  Intelligent:  {intelligent_avg:.2f}")

    wins = sum(
        intelligent["average_wait"] < fixed["average_wait"]
        for fixed, intelligent in zip(fixed_runs, intelligent_runs)
    )

    mean_fixed_wait = average(fixed_runs, "average_wait")
    mean_intelligent_wait = average(
        intelligent_runs, "average_wait"
    )

    overall_improvement = (
        (mean_fixed_wait - mean_intelligent_wait)
        / mean_fixed_wait * 100
        if mean_fixed_wait > 0 else 0
    )

    print("\n" + "=" * 55)
    print("RELIABILITY SUMMARY")
    print("=" * 55)

    print(f"Intelligent controller wins: {wins}/10 runs")
    print(
        "Average waiting-time improvement:",
        f"{overall_improvement:.2f}%"
    )


if __name__ == "__main__":
    main()
