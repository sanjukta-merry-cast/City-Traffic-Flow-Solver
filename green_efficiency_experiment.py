
from traffic_signal_controller import TrafficSignalController
from traffic_simulation import TrafficSimulation


SCENARIOS = {
    "Heavy North, light South": {
        "N": 30, "S": 2, "E": 8, "W": 8
    },
    "Heavy West, light East": {
        "N": 8, "S": 8, "E": 2, "W": 30
    },
    "Unequal traffic in both phases": {
        "N": 30, "S": 2, "E": 25, "W": 3
    },
    "Balanced traffic": {
        "N": 10, "S": 10, "E": 10, "W": 10
    }
}

SIMULATION_DURATION = 3600


def run_experiment(name, arrival_rates, seed=42):

    print("\n" + "=" * 85)
    print("SCENARIO:", name)
    print("=" * 85)

    simulation = TrafficSimulation(
        arrival_rates=arrival_rates,
        seed=seed,
        service_rate=1
    )

    controller = TrafficSignalController()

    green_seconds = {d: 0 for d in "NSEW"}
    idle_opportunities = {d: 0 for d in "NSEW"}
    vehicles_served = {d: 0 for d in "NSEW"}

    while simulation.time < SIMULATION_DURATION:

        traffic = simulation.get_traffic_data()
        decision = controller.select_phase(traffic)

        duration = decision["green_duration"]

        if decision["phase"] == "NORTH_SOUTH":
            directions = {"N", "S"}
        else:
            directions = {"E", "W"}

        actual_green = min(
            duration,
            SIMULATION_DURATION - simulation.time
        )

        for _ in range(actual_green):

            for direction in directions:

                road = simulation.roads[direction]

                green_seconds[direction] += 1

                # An idle opportunity occurs when the road
                # has no vehicle waiting before this second's service.
                if not road["queue"]:
                    idle_opportunities[direction] += 1

                previous_departures = road["total_departed"]

                simulation.step({direction})

                newly_departed = (
                    road["total_departed"] - previous_departures
                )

                vehicles_served[direction] += newly_departed

            simulation.time += 0  # No additional time advancement

        # The loop above advances the simulation once per direction.
        # Correct the time handling by using the dedicated cycle below.

        break

    # Restart with a clean simulation and run the experiment
    # with simultaneous service on both green approaches.

    simulation = TrafficSimulation(
        arrival_rates=arrival_rates,
        seed=seed,
        service_rate=1
    )

    controller = TrafficSignalController()

    green_seconds = {d: 0 for d in "NSEW"}
    idle_opportunities = {d: 0 for d in "NSEW"}
    vehicles_served = {d: 0 for d in "NSEW"}

    while simulation.time < SIMULATION_DURATION:

        decision = controller.select_phase(
            simulation.get_traffic_data()
        )

        if decision["phase"] == "NORTH_SOUTH":
            directions = {"N", "S"}
        else:
            directions = {"E", "W"}

        actual_green = min(
            decision["green_duration"],
            SIMULATION_DURATION - simulation.time
        )

        for _ in range(actual_green):

            for direction in directions:
                green_seconds[direction] += 1

                if not simulation.roads[direction]["queue"]:
                    idle_opportunities[direction] += 1

            previous = {
                d: simulation.roads[d]["total_departed"]
                for d in directions
            }

            simulation.step(directions)

            for direction in directions:
                vehicles_served[direction] += (
                    simulation.roads[direction]["total_departed"]
                    - previous[direction]
                )

        remaining = SIMULATION_DURATION - simulation.time

        transition = min(
            controller.yellow_time + controller.all_red_time,
            remaining
        )

        for _ in range(transition):
            simulation.step()

    print("\nGREEN TIME AND SERVICE ANALYSIS")
    print("-" * 85)

    print(
        f"{'Road':<8}{'Green sec':<13}{'Served':<12}"
        f"{'Idle slots':<13}{'Idle %':<12}"
    )

    for direction in "NSEW":

        total = green_seconds[direction]
        idle = idle_opportunities[direction]

        idle_percentage = (
            idle / total * 100 if total else 0
        )

        print(
            f"{direction:<8}{total:<13}{vehicles_served[direction]:<12}"
            f"{idle:<13}{idle_percentage:<12.2f}"
        )

    print("\nWAITING-TIME AND QUEUE ANALYSIS")
    print("-" * 85)

    print(
        f"{'Road':<8}{'Arrived':<12}{'Departed':<12}"
        f"{'Remaining':<12}{'Average wait':<15}"
    )

    for direction in "NSEW":

        road = simulation.roads[direction]

        arrived = road["total_arrived"]
        departed = road["total_departed"]
        remaining = len(road["queue"])

        completed_wait = road["total_waiting"]

        unfinished_wait = sum(
            simulation.time - arrival_time
            for arrival_time in road["queue"]
        )

        average_wait = (
            (completed_wait + unfinished_wait) / arrived
            if arrived else 0
        )

        print(
            f"{direction:<8}{arrived:<12}{departed:<12}"
            f"{remaining:<12}{average_wait:<15.2f}"
        )

    print("\nINTERPRETATION")
    print("-" * 85)

    for direction in "NSEW":
        total = green_seconds[direction]
        idle = idle_opportunities[direction]

        percentage = idle / total * 100 if total else 0

        print(
            f"{direction}: {percentage:.2f}% of its green seconds "
            "had no waiting vehicle."
        )


if __name__ == "__main__":

    for scenario_name, rates in SCENARIOS.items():
        run_experiment(scenario_name, rates)
