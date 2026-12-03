
from traffic_signal_controller import TrafficSignalController
from traffic_simulation import TrafficSimulation


SIMULATION_DURATION = 3600
SEED = 42

SCENARIOS = {
    "Balanced Traffic": {
        "N": 10,
        "S": 10,
        "E": 10,
        "W": 10
    },

    "Heavy North Traffic": {
        "N": 30,
        "S": 8,
        "E": 8,
        "W": 8
    },

    "Heavy West Traffic": {
        "N": 8,
        "S": 8,
        "E": 8,
        "W": 30
    },

    "Heavy Traffic Everywhere": {
        "N": 25,
        "S": 25,
        "E": 25,
        "W": 25
    }
}


def run_scenario(name, arrival_rates):

    simulation = TrafficSimulation(
        arrival_rates=arrival_rates,
        seed=SEED,
        service_rate=1
    )

    controller = TrafficSignalController()

    green_time = {
        "N": 0,
        "S": 0,
        "E": 0,
        "W": 0
    }

    phase_selections = {
        "NORTH_SOUTH": 0,
        "EAST_WEST": 0
    }

    max_wait_seen = {
        "N": 0,
        "S": 0,
        "E": 0,
        "W": 0
    }

    while simulation.time < SIMULATION_DURATION:

        traffic = simulation.get_traffic_data()
        decision = controller.select_phase(traffic)

        phase = decision["phase"]
        phase_selections[phase] += 1

        if phase == "NORTH_SOUTH":
            green_directions = {"N", "S"}
        else:
            green_directions = {"E", "W"}

        remaining = SIMULATION_DURATION - simulation.time

        actual_green = min(
            decision["green_duration"],
            remaining
        )

        for direction in green_directions:
            green_time[direction] += actual_green

        for _ in range(actual_green):
            simulation.step(green_directions)

            current_traffic = simulation.get_traffic_data()

            for direction, data in current_traffic.items():
                max_wait_seen[direction] = max(
                    max_wait_seen[direction],
                    data["waiting_time"]
                )

        transition_time = (
            controller.yellow_time + controller.all_red_time
        )

        actual_transition = min(
            transition_time,
            SIMULATION_DURATION - simulation.time
        )

        for _ in range(actual_transition):
            simulation.step()

    results = {}

    for direction, road in simulation.roads.items():

        arrived = road["total_arrived"]
        departed = road["total_departed"]

        remaining_wait = sum(
            simulation.time - arrival_time
            for arrival_time in road["queue"]
        )

        total_wait = road["total_waiting"] + remaining_wait

        average_wait = (
            total_wait / arrived if arrived else 0
        )

        results[direction] = {
            "arrived": arrived,
            "departed": departed,
            "remaining": len(road["queue"]),
            "average_wait": average_wait,
            "maximum_wait": max_wait_seen[direction],
            "green_share": (
                green_time[direction]
                / SIMULATION_DURATION * 100
            )
        }

    print("\n" + "=" * 65)
    print("SCENARIO:", name)
    print("=" * 65)

    print("\nPhase selections:")

    for phase, count in phase_selections.items():
        print(f"{phase}: {count}")

    print("\nDirection-wise results:")

    print(
        f"{'Road':<8}{'Arrived':<10}{'Departed':<11}"
        f"{'Queue':<9}{'Avg Wait':<12}{'Max Wait':<11}"
        f"{'Green %':<10}"
    )

    for direction, data in results.items():

        print(
            f"{direction:<8}"
            f"{data['arrived']:<10}"
            f"{data['departed']:<11}"
            f"{data['remaining']:<9}"
            f"{data['average_wait']:<12.2f}"
            f"{data['maximum_wait']:<11}"
            f"{data['green_share']:<10.2f}"
        )

    return results


def main():

    all_results = {}

    for name, rates in SCENARIOS.items():
        all_results[name] = run_scenario(name, rates)

    print("\n" + "=" * 65)
    print("MULTI-SCENARIO FAIRNESS SUMMARY")
    print("=" * 65)

    for scenario, results in all_results.items():

        average_wait = sum(
            data["average_wait"]
            for data in results.values()
        ) / 4

        maximum_wait = max(
            data["maximum_wait"]
            for data in results.values()
        )

        maximum_queue = max(
            data["remaining"]
            for data in results.values()
        )

        print(
            f"{scenario:<30}"
            f"Avg wait: {average_wait:>7.2f}s | "
            f"Max wait: {maximum_wait:>4}s | "
            f"Largest final queue: {maximum_queue}"
        )


if __name__ == "__main__":
    main()
