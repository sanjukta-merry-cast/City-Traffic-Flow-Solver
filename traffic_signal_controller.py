
class TrafficSignalController:
    """
    Rule-based intelligent traffic signal controller.

    Features:
    - Four-way intersection
    - North-South and East-West phases
    - Individual road congestion analysis
    - Weighted traffic-demand scoring
    - Waiting-time fairness
    - Starvation prevention
    - Adaptive green duration
    - Green, yellow and all-red transitions

    Educational simulation only. Not certified for real-world control.
    """

    def __init__(
        self,
        min_green=10,
        max_green=60,
        yellow_time=3,
        all_red_time=1,
        max_wait_threshold=120
    ):
        values = {
            "min_green": min_green,
            "max_green": max_green,
            "yellow_time": yellow_time,
            "all_red_time": all_red_time,
            "max_wait_threshold": max_wait_threshold
        }

        for name, value in values.items():
            if (
                not isinstance(value, int)
                or isinstance(value, bool)
            ):
                raise ValueError(f"{name} must be an integer.")

        if min_green <= 0:
            raise ValueError("Minimum green time must be positive.")

        if max_green < min_green:
            raise ValueError(
                "Maximum green time cannot be less than minimum green time."
            )

        if yellow_time <= 0 or all_red_time <= 0:
            raise ValueError(
                "Yellow and all-red times must be positive."
            )

        if max_wait_threshold <= 0:
            raise ValueError(
                "Maximum waiting threshold must be positive."
            )

        self.min_green = min_green
        self.max_green = max_green
        self.yellow_time = yellow_time
        self.all_red_time = all_red_time
        self.max_wait_threshold = max_wait_threshold

        self.last_phase = None

    def validate_traffic(self, traffic):
        """Validate all four approaches and their traffic data."""

        required_roads = {"N", "S", "E", "W"}

        if (
            not isinstance(traffic, dict)
            or set(traffic.keys()) != required_roads
        ):
            raise ValueError(
                "Traffic data must contain exactly N, S, E and W."
            )

        for direction in required_roads:
            road = traffic[direction]

            if not isinstance(road, dict):
                raise ValueError(
                    f"Invalid traffic data for direction {direction}."
                )

            required_fields = {
                "vehicles", "capacity", "waiting_time"
            }

            if not required_fields.issubset(road.keys()):
                raise ValueError(
                    f"Missing traffic information for {direction}."
                )

            for field in required_fields:
                value = road[field]

                if (
                    not isinstance(value, int)
                    or isinstance(value, bool)
                ):
                    raise ValueError(
                        f"{field} for {direction} must be an integer."
                    )

            if road["vehicles"] < 0:
                raise ValueError("Vehicle count cannot be negative.")

            if road["capacity"] <= 0:
                raise ValueError("Road capacity must be positive.")

            if road["waiting_time"] < 0:
                raise ValueError("Waiting time cannot be negative.")

    def calculate_priority(self, roads):
        """
        Calculate weighted priority for a signal phase.

        Congestion weight: 60%
        Waiting-time urgency weight: 40%
        """

        if not roads:
            raise ValueError("At least one road is required.")

        congestion_scores = []
        waiting_scores = []

        for road in roads:
            congestion = min(
                road["vehicles"] / road["capacity"],
                1.0
            )

            waiting = min(
                road["waiting_time"] / self.max_wait_threshold,
                1.0
            )

            congestion_scores.append(congestion)
            waiting_scores.append(waiting)

        average_congestion = (
            sum(congestion_scores) / len(congestion_scores)
        )

        average_waiting = (
            sum(waiting_scores) / len(waiting_scores)
        )

        peak_congestion = max(congestion_scores)
        peak_waiting = max(waiting_scores)

        priority = (
            0.60 * (
                0.70 * average_congestion
                + 0.30 * peak_congestion
            )
            +
            0.40 * (
                0.70 * average_waiting
                + 0.30 * peak_waiting
            )
        )

        return priority

    def select_phase(self, traffic):
        """Select the phase using demand and starvation prevention."""

        self.validate_traffic(traffic)

        ns_roads = [traffic["N"], traffic["S"]]
        ew_roads = [traffic["E"], traffic["W"]]

        ns_priority = self.calculate_priority(ns_roads)
        ew_priority = self.calculate_priority(ew_roads)

        ns_wait = max(
            road["waiting_time"] for road in ns_roads
        )

        ew_wait = max(
            road["waiting_time"] for road in ew_roads
        )

        threshold = self.max_wait_threshold

        if ns_wait >= threshold and ew_wait < threshold:
            selected_phase = "NORTH_SOUTH"

        elif ew_wait >= threshold and ns_wait < threshold:
            selected_phase = "EAST_WEST"

        elif ns_wait >= threshold and ew_wait >= threshold:
            if ns_wait > ew_wait:
                selected_phase = "NORTH_SOUTH"

            elif ew_wait > ns_wait:
                selected_phase = "EAST_WEST"

            else:
                selected_phase = (
                    "EAST_WEST"
                    if self.last_phase == "NORTH_SOUTH"
                    else "NORTH_SOUTH"
                )

        elif ns_priority > ew_priority:
            selected_phase = "NORTH_SOUTH"

        elif ew_priority > ns_priority:
            selected_phase = "EAST_WEST"

        else:
            selected_phase = (
                "EAST_WEST"
                if self.last_phase == "NORTH_SOUTH"
                else "NORTH_SOUTH"
            )

        self.last_phase = selected_phase

        selected_priority = (
            ns_priority
            if selected_phase == "NORTH_SOUTH"
            else ew_priority
        )

        green_duration = round(
            self.min_green
            + (
                self.max_green - self.min_green
            ) * selected_priority
        )

        green_duration = max(
            self.min_green,
            min(green_duration, self.max_green)
        )

        return {
            "phase": selected_phase,
            "priority": selected_priority,
            "green_duration": green_duration
        }

    def get_signal_states(self, phase):
        """Return signal states for all four approaches."""

        if phase == "NORTH_SOUTH":
            return {
                "N": "GREEN",
                "S": "GREEN",
                "E": "RED",
                "W": "RED"
            }

        if phase == "EAST_WEST":
            return {
                "N": "RED",
                "S": "RED",
                "E": "GREEN",
                "W": "GREEN"
            }

        raise ValueError("Unknown traffic signal phase.")

    def run_cycle(self, traffic):
        """Display one complete simulated signal cycle."""

        decision = self.select_phase(traffic)
        phase = decision["phase"]

        print("\n================================")
        print("   INTELLIGENT TRAFFIC CONTROL")
        print("================================")

        print("\nSelected phase:", phase)
        print("Priority score:", round(decision["priority"], 3))
        print(
            "Green duration:",
            decision["green_duration"],
            "seconds"
        )

        print("\n--- GREEN SIGNAL ---")
        print(self.get_signal_states(phase))

        print(
            "\nGreen signal remains active for",
            decision["green_duration"],
            "seconds."
        )

        print("\n--- YELLOW TRANSITION ---")
        print("The active green approaches change to YELLOW.")
        print("Duration:", self.yellow_time, "seconds")

        print("\n--- ALL-RED SAFETY INTERVAL ---")
        print("All four approaches show RED.")
        print("Duration:", self.all_red_time, "seconds")

        print("\nNext decision will select the following phase.")
