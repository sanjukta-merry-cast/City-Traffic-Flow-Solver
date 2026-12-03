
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

    max_wait = {d: 0 for d in "NSEW"}

    while simulation.time < SIMULATION_DURATION:

        traffic = simulation.get_traffic_data()

        decision = controller.select_phase(traffic)

        if decision["phase"] == "NORTH_SOUTH":
            green_directions = {"N", "S"}
        else:
            green_directions = {"E", "W"}

        green_duration = min(
            decision["green_duration"],
            SIMULATION_DURATION - simulation.time
        )

        for _ in range(green_duration):

            # Measure vehicles before they depart.
            for direction in "NSEW":

                queue = simulation.roads[direction]["queue"]

                if queue:
                    oldest_wait = simulation.time - queue[0]

                    max_wait[direction] = max(
                        max_wait[direction],
                        oldest_wait
                    )

                # Record the wait of vehicles departing this second.
                if direction in green_directions:

                    for arrival_time in list(queue)[
                        :simulation.service_rate
                    ]:

                        departure_wait = (
                            simulation.time - arrival_time
                        )

                        max_wait[direction] = max(
                            max_wait[direction],
                            departure_wait
                        )

            simulation.step(green_directions)

            # Measure waiting time after every simulated second.
            for direction in "NSEW":

                queue = simulation.roads[direction]["queue"]

                if queue:
                    oldest_wait = simulation.time - queue[0]

                    max_wait[direction] = max(
                        max_wait[direction],
                        oldest_wait
                    )

        transition_time = (
            controller.yellow_time + controller.all_red_time
        )

        transition_time = min(
            transition_time,
            SIMULATION_DURATION - simulation.time
        )

        for _ in range(transition_time):

            simulation.step()

            for direction in "NSEW":

                queue = simulation.roads[direction]["queue"]

                if queue:
                    oldest_wait = simulation.time - queue[0]

                    max_wait[direction] = max(
                        max_wait[direction],
                        oldest_wait
                    )

    results = {}

    for direction, road in simulation.roads.items():

        arrived = road["total_arrived"]
        departed = road["total_departed"]
        remaining = len(road["queue"])

        unfinished_wait = sum(
            simulation.time - arrival_time
            for arrival_time in road["queue"]
        )

        total_wait = road["total_waiting"] + unfinished_wait

        average_wait = (
            total_wait / arrived if arrived else 0
        )

        completion = (
            departed / arrived * 100 if arrived else 0
        )

        results[direction] = {
            "arrived": arrived,
            "departed": departed,
            "remaining": remaining,
            "completion": completion,
            "average_wait": average_wait,
            "max_wait": max_wait[direction]
        }

    return results


def main():

    print("=" * 95)
    print("             ACCURATE WAITING-TIME VALIDATION")
    print("=" * 95)

    for scenario_name, rates in SCENARIOS.items():

        all_results = {d: [] for d in "NSEW"}

        print("\n" + "=" * 95)
        print("SCENARIO:", scenario_name)
        print("=" * 95)

        for seed in SEEDS:

            results = run_experiment(rates, seed)

            print(f"\nSeed: {seed}")

            print(
                f"{'Road':<8}{'Arrived':<12}{'Departed':<12}"
                f"{'Remaining':<12}{'Completion %':<16}"
                f"{'Average Wait':<16}{'Maximum Wait':<15}"
            )

            for direction in "NSEW":

                r = results[direction]
                all_results[direction].append(r)

                print(
                    f"{direction:<8}"
                    f"{r['arrived']:<12}"
                    f"{r['departed']:<12}"
                    f"{r['remaining']:<12}"
                    f"{r['completion']:<16.2f}"
                    f"{r['average_wait']:<16.2f}"
                    f"{r['max_wait']:<15}"
                )

        print("\n--- 10-SEED AVERAGES BY ROAD ---")

        print(
            f"{'Road':<8}{'Completion %':<16}"
            f"{'Average Wait':<16}{'Avg Remaining':<17}"
            f"{'Avg Maximum Wait':<20}{'Worst Maximum Wait':<20}"
        )

        for direction in "NSEW":

            records = all_results[direction]

            avg_completion = sum(
                r["completion"] for r in records
            ) / len(records)

            avg_wait = sum(
                r["average_wait"] for r in records
            ) / len(records)

            avg_remaining = sum(
                r["remaining"] for r in records
            ) / len(records)

            avg_max_wait = sum(
                r["max_wait"] for r in records
            ) / len(records)

            worst_max_wait = max(
                r["max_wait"] for r in records
            )

            print(
                f"{direction:<8}"
                f"{avg_completion:<16.2f}"
                f"{avg_wait:<16.2f}"
                f"{avg_remaining:<17.2f}"
                f"{avg_max_wait:<20.2f}"
                f"{worst_max_wait:<20}"
            )


if __name__ == "__main__":
    main()
