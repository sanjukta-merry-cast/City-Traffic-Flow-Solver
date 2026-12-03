
from traffic_signal_controller import TrafficSignalController
from traffic_simulation import TrafficSimulation

SIMULATION_DURATION = 3600
SEEDS = range(42, 52)

SCENARIOS = {
    "Balanced Traffic": {
        "N": 10, "S": 10, "E": 10, "W": 10
    },
    "Heavy North Traffic": {
        "N": 30, "S": 8, "E": 8, "W": 8
    },
    "Heavy West Traffic": {
        "N": 8, "S": 8, "E": 8, "W": 30
    },
    "Heavy Traffic Everywhere": {
        "N": 25, "S": 25, "E": 25, "W": 25
    }
}


def run_experiment(arrival_rates, seed):

    simulation = TrafficSimulation(
        arrival_rates=arrival_rates,
        seed=seed,
        service_rate=1
    )

    controller = TrafficSignalController()

    while simulation.time < SIMULATION_DURATION:

        traffic = simulation.get_traffic_data()
        decision = controller.select_phase(traffic)

        if decision["phase"] == "NORTH_SOUTH":
            green_directions = {"N", "S"}
        else:
            green_directions = {"E", "W"}

        remaining_time = SIMULATION_DURATION - simulation.time

        green_duration = min(
            decision["green_duration"],
            remaining_time
        )

        for _ in range(green_duration):
            simulation.step(green_directions)

        transition_time = (
            controller.yellow_time + controller.all_red_time
        )

        actual_transition = min(
            transition_time,
            SIMULATION_DURATION - simulation.time
        )

        for _ in range(actual_transition):
            simulation.step()

    total_arrived = sum(
        road["total_arrived"]
        for road in simulation.roads.values()
    )

    total_departed = sum(
        road["total_departed"]
        for road in simulation.roads.values()
    )

    total_remaining = sum(
        len(road["queue"])
        for road in simulation.roads.values()
    )

    total_waiting = sum(
        road["total_waiting"]
        for road in simulation.roads.values()
    )

    unfinished_waiting = sum(
        sum(
            simulation.time - arrival_time
            for arrival_time in road["queue"]
        )
        for road in simulation.roads.values()
    )

    average_wait = (
        (total_waiting + unfinished_waiting) / total_arrived
        if total_arrived else 0
    )

    throughput = (
        total_departed / (SIMULATION_DURATION / 60)
    )

    departure_percentage = (
        total_departed / total_arrived * 100
        if total_arrived else 0
    )

    return {
        "arrived": total_arrived,
        "departed": total_departed,
        "remaining": total_remaining,
        "throughput": throughput,
        "departure_percentage": departure_percentage,
        "average_wait": average_wait
    }


def main():

    print("=" * 85)
    print("             MULTI-SEED THROUGHPUT EXPERIMENT")
    print("=" * 85)

    for scenario_name, arrival_rates in SCENARIOS.items():

        results = []

        print("\n" + "=" * 85)
        print("SCENARIO:", scenario_name)
        print("=" * 85)

        print(
            f"{'Seed':<8}{'Arrived':<12}{'Departed':<12}"
            f"{'Remaining':<12}{'Throughput/min':<18}"
            f"{'Completed %':<15}{'Avg Wait':<12}"
        )

        for seed in SEEDS:

            result = run_experiment(arrival_rates, seed)
            results.append(result)

            print(
                f"{seed:<8}"
                f"{result['arrived']:<12}"
                f"{result['departed']:<12}"
                f"{result['remaining']:<12}"
                f"{result['throughput']:<18.2f}"
                f"{result['departure_percentage']:<15.2f}"
                f"{result['average_wait']:<12.2f}"
            )

        count = len(results)

        average_arrived = sum(
            r["arrived"] for r in results
        ) / count

        average_departed = sum(
            r["departed"] for r in results
        ) / count

        average_remaining = sum(
            r["remaining"] for r in results
        ) / count

        average_throughput = sum(
            r["throughput"] for r in results
        ) / count

        average_completion = sum(
            r["departure_percentage"] for r in results
        ) / count

        average_wait = sum(
            r["average_wait"] for r in results
        ) / count

        print("\n--- 10-SEED SUMMARY ---")

        print("Average arrivals:", round(average_arrived, 2))
        print("Average departures:", round(average_departed, 2))
        print("Average remaining queue:", round(average_remaining, 2))
        print("Average throughput:", round(average_throughput, 2),
              "vehicles/minute")
        print("Average completion:", round(average_completion, 2), "%")
        print("Average waiting time:", round(average_wait, 2), "seconds")


if __name__ == "__main__":
    main()
