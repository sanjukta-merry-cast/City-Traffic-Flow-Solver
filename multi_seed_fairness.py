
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

    green_time = {d: 0 for d in "NSEW"}
    max_wait = {d: 0 for d in "NSEW"}
    phase_count = {"NORTH_SOUTH": 0, "EAST_WEST": 0}

    while simulation.time < SIMULATION_DURATION:

        traffic = simulation.get_traffic_data()

        for direction in "NSEW":
            max_wait[direction] = max(
                max_wait[direction],
                traffic[direction]["waiting_time"]
            )

        decision = controller.select_phase(traffic)
        phase = decision["phase"]
        phase_count[phase] += 1

        if phase == "NORTH_SOUTH":
            directions = {"N", "S"}
        else:
            directions = {"E", "W"}

        green_duration = min(
            decision["green_duration"],
            SIMULATION_DURATION - simulation.time
        )

        for direction in directions:
            green_time[direction] += green_duration

        for _ in range(green_duration):
            simulation.step(directions)

        transition = (
            controller.yellow_time + controller.all_red_time
        )

        transition = min(
            transition,
            SIMULATION_DURATION - simulation.time
        )

        for _ in range(transition):
            simulation.step()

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
            "max_wait": max_wait[direction],
            "green_share": (
                green_time[direction] / SIMULATION_DURATION * 100
            )
        }

    return results, phase_count


def main():

    print("=" * 95)
    print("             MULTI-SEED FAIRNESS VALIDATION")
    print("=" * 95)

    for scenario_name, rates in SCENARIOS.items():

        print("\n" + "=" * 95)
        print("SCENARIO:", scenario_name)
        print("=" * 95)

        all_results = {d: [] for d in "NSEW"}

        for seed in SEEDS:

            results, phases = run_experiment(rates, seed)

            print(f"\nSeed: {seed}")
            print(
                f"{'Road':<8}{'Arrived':<12}{'Departed':<12}"
                f"{'Remaining':<12}{'Completion %':<16}"
                f"{'Avg Wait':<13}{'Max Wait':<12}"
                f"{'Green Share %':<15}"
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
                    f"{r['average_wait']:<13.2f}"
                    f"{r['max_wait']:<12}"
                    f"{r['green_share']:<15.2f}"
                )

            print(
                "Phase selections:",
                "NS =", phases["NORTH_SOUTH"],
                "| EW =", phases["EAST_WEST"]
            )

        print("\n--- 10-SEED AVERAGES BY ROAD ---")

        print(
            f"{'Road':<8}{'Avg Completion %':<20}"
            f"{'Avg Wait':<15}{'Avg Remaining':<18}"
            f"{'Avg Green Share %':<20}"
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

            avg_green = sum(
                r["green_share"] for r in records
            ) / len(records)

            print(
                f"{direction:<8}"
                f"{avg_completion:<20.2f}"
                f"{avg_wait:<15.2f}"
                f"{avg_remaining:<18.2f}"
                f"{avg_green:<20.2f}"
            )


if __name__ == "__main__":
    main()
