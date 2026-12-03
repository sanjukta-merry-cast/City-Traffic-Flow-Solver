from traffic_signal_controller import TrafficSignalController
from traffic_simulation import TrafficSimulation


def run_fairness_experiment():

    simulation = TrafficSimulation(
        arrival_rates={
            "N": 12,
            "S": 10,
            "E": 8,
            "W": 7
        },
        seed=42,
        service_rate=1
    )

    controller = TrafficSignalController()

    simulation_duration = 3600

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

    while simulation.time < simulation_duration:

        traffic = simulation.get_traffic_data()

        decision = controller.select_phase(traffic)

        phase = decision["phase"]
        green_duration = decision["green_duration"]

        phase_selections[phase] += 1

        if phase == "NORTH_SOUTH":
            green_directions = {"N", "S"}

        else:
            green_directions = {"E", "W"}

        remaining_time = simulation_duration - simulation.time

        actual_green = min(
            green_duration,
            remaining_time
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

        # Run yellow and all-red intervals only if time remains.
        transition_time = (
            controller.yellow_time
            + controller.all_red_time
        )

        actual_transition = min(
            transition_time,
            simulation_duration - simulation.time
        )

        for _ in range(actual_transition):
            simulation.step()

    print("\n======================================")
    print("       TRAFFIC FAIRNESS EXPERIMENT")
    print("======================================")

    print("Simulation duration:", simulation.time, "seconds")

    print("\n--- PHASE SELECTIONS ---")

    for phase, count in phase_selections.items():
        print(phase, ":", count)

    print("\n--- DIRECTION-WISE GREEN TIME ---")

    for direction, seconds in green_time.items():
        percentage = seconds / simulation_duration * 100

        print(
            direction,
            "| Green:", seconds, "seconds",
            "| Share:", round(percentage, 2), "%"
        )

    print("\n--- DIRECTION-WISE WAITING STATISTICS ---")

    for direction, road in simulation.roads.items():

        departed = road["total_departed"]
        arrived = road["total_arrived"]

        average_completed_wait = (
            road["total_waiting"] / departed
            if departed > 0
            else 0
        )

        remaining_wait = sum(
            simulation.time - arrival_time
            for arrival_time in road["queue"]
        )

        total_wait = (
            road["total_waiting"] + remaining_wait
        )

        average_wait_per_arrival = (
            total_wait / arrived
            if arrived > 0
            else 0
        )

        print(
            direction,
            "| Arrived:", arrived,
            "| Departed:", departed,
            "| Remaining:", len(road["queue"]),
            "| Avg completed wait:",
            round(average_completed_wait, 2), "s",
            "| Avg wait per arrival:",
            round(average_wait_per_arrival, 2), "s",
            "| Maximum observed wait:",
            max_wait_seen[direction], "s"
        )


if __name__ == "__main__":
    run_fairness_experiment()