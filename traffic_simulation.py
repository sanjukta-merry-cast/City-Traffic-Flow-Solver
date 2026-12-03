


import random
import math
from collections import deque


class TrafficSimulation:
    """
    Four-way traffic simulation with:
    - Poisson vehicle arrivals
    - FIFO vehicle queues
    - Signal-controlled departures
    - Vehicle waiting-time tracking
    """

    DIRECTIONS = {"N", "S", "E", "W"}
    ROAD_CAPACITY = 50

    def __init__(self, arrival_rates=None, seed=42, service_rate=1):

        if arrival_rates is None:
            arrival_rates = {
                "N": 12,
                "S": 10,
                "E": 8,
                "W": 7
            }

        if not isinstance(arrival_rates, dict):
            raise ValueError("Arrival rates must be a dictionary.")

        if set(arrival_rates.keys()) != self.DIRECTIONS:
            raise ValueError("All four directions are required.")

        if (
            not isinstance(service_rate, int)
            or isinstance(service_rate, bool)
            or service_rate <= 0
        ):
            raise ValueError("Service rate must be a positive integer.")

        for direction, rate in arrival_rates.items():

            if (
                not isinstance(rate, (int, float))
                or isinstance(rate, bool)
                or not math.isfinite(rate)
                or rate < 0
            ):
                raise ValueError(
                    f"Invalid arrival rate for {direction}."
                )

        self.random = random.Random(seed)
        self.service_rate = service_rate
        self.time = 0
        self.roads = {}

        for direction, rate in arrival_rates.items():

            self.roads[direction] = {
                "queue": deque(),
                "arrival_rate": rate,
                "total_arrived": 0,
                "total_departed": 0,
                "total_waiting": 0
            }

    def generate_arrivals(self):
        """Generate vehicles using a Poisson arrival model."""

        for road in self.roads.values():

            rate = road["arrival_rate"] / 60

            # Zero arrival rate must produce zero vehicles.
            if rate == 0:
                arrivals = 0

            else:
                limit = math.exp(-rate)

                product = 1.0
                count = 0

                while product > limit:
                    product *= self.random.random()
                    count += 1

                arrivals = count - 1

            for _ in range(arrivals):
                road["queue"].append(self.time)

            road["total_arrived"] += arrivals

    def process_departures(self, green_directions):
        """Release vehicles from approaches with green signals."""

        for direction in green_directions:

            road = self.roads[direction]

            vehicles_to_release = min(
                len(road["queue"]),
                self.service_rate
            )

            for _ in range(vehicles_to_release):

                arrival_time = road["queue"].popleft()

                waiting_time = self.time - arrival_time

                road["total_waiting"] += waiting_time
                road["total_departed"] += 1

    def step(self, green_directions=None):
        """Advance the simulation by one second."""

        if green_directions is None:
            green_directions = set()

        if not isinstance(green_directions, (set, list, tuple)):
            raise ValueError(
                "Green directions must be a set, list, or tuple."
            )

        green_directions = set(green_directions)

        if not green_directions.issubset(self.DIRECTIONS):
            raise ValueError("Invalid green signal direction.")

        # First, serve vehicles already waiting.
        self.process_departures(green_directions)

        # Next, generate new vehicles.
        self.generate_arrivals()

        # Finally, advance simulation time.
        self.time += 1

    def get_traffic_data(self):
        """Prepare traffic information for the signal controller."""

        traffic = {}

        for direction, road in self.roads.items():

            queue = road["queue"]

            oldest_wait = (
                self.time - queue[0]
                if queue else 0
            )

            traffic[direction] = {
                "vehicles": len(queue),
                "capacity": self.ROAD_CAPACITY,
                "waiting_time": oldest_wait
            }

        return traffic

    def run_cycle(self, controller):
        """Run one complete signal cycle with vehicle movement."""

        traffic = self.get_traffic_data()
        decision = controller.select_phase(traffic)

        phase = decision["phase"]
        green_duration = decision["green_duration"]

        if phase == "NORTH_SOUTH":
            green_directions = {"N", "S"}

        elif phase == "EAST_WEST":
            green_directions = {"E", "W"}

        else:
            raise ValueError("Controller returned an invalid phase.")

        print("\n================================")
        print("   INTELLIGENT TRAFFIC SIMULATION")
        print("================================")

        print("Simulation time:", self.time, "seconds")
        print("Selected phase:", phase)
        print("Priority:", round(decision["priority"], 3))
        print("Green duration:", green_duration, "seconds")

        print("\n--- GREEN SIGNAL ---")

        for _ in range(green_duration):
            self.step(green_directions)

        print("Vehicles moving through green approaches.")

        print("\n--- YELLOW TRANSITION ---")

        for _ in range(controller.yellow_time):
            self.step()

        print("Yellow duration:", controller.yellow_time, "seconds")

        print("\n--- ALL-RED INTERVAL ---")

        for _ in range(controller.all_red_time):
            self.step()

        print("All-red duration:", controller.all_red_time, "seconds")

        self.display_status()

        return decision

    def display_status(self):
        """Display traffic statistics."""

        print("\n--- TRAFFIC SIMULATION STATUS ---")
        print("Simulation time:", self.time, "seconds")

        for direction, road in self.roads.items():

            average_wait = (
                road["total_waiting"] / road["total_departed"]
                if road["total_departed"] > 0
                else 0
            )

            print(
                direction,
                "| Queue:", len(road["queue"]),
                "| Arrived:", road["total_arrived"],
                "| Departed:", road["total_departed"],
                "| Average completed wait:",
                round(average_wait, 2), "seconds"
            )
