
import unittest

from traffic_simulation import TrafficSimulation
from traffic_signal_controller import TrafficSignalController


class TestTrafficSimulation(unittest.TestCase):

    def test_initial_queues_are_empty(self):
        simulation = TrafficSimulation()

        for direction in ["N", "S", "E", "W"]:
            self.assertEqual(
                len(simulation.roads[direction]["queue"]), 0
            )

    def test_invalid_arrival_rates_rejected(self):
        with self.assertRaises(ValueError):
            TrafficSimulation(arrival_rates={"N": 1})

    def test_negative_arrival_rate_rejected(self):
        with self.assertRaises(ValueError):
            TrafficSimulation(
                arrival_rates={"N": -1, "S": 1, "E": 1, "W": 1}
            )

    def test_non_finite_arrival_rates_rejected(self):
        for invalid_rate in [float("nan"), float("inf"), float("-inf")]:
            with self.subTest(rate=invalid_rate):
                with self.assertRaises(ValueError):
                    TrafficSimulation(
                        arrival_rates={
                            "N": invalid_rate,
                            "S": 1,
                            "E": 1,
                            "W": 1
                        }
                    )

    def test_invalid_service_rate_rejected(self):
        with self.assertRaises(ValueError):
            TrafficSimulation(service_rate=0)

    def test_simulation_time_advances(self):
        simulation = TrafficSimulation(
            arrival_rates={"N": 0, "S": 0, "E": 0, "W": 0}
        )

        simulation.step()
        self.assertEqual(simulation.time, 1)

    def test_vehicle_departure_on_green(self):
        simulation = TrafficSimulation(
            arrival_rates={"N": 0, "S": 0, "E": 0, "W": 0}
        )

        simulation.roads["N"]["queue"].append(0)
        simulation.step({"N", "S"})

        self.assertEqual(len(simulation.roads["N"]["queue"]), 0)
        self.assertEqual(simulation.roads["N"]["total_departed"], 1)

    def test_vehicle_does_not_depart_on_red(self):
        simulation = TrafficSimulation(
            arrival_rates={"N": 0, "S": 0, "E": 0, "W": 0}
        )

        simulation.roads["N"]["queue"].append(0)
        simulation.step({"E", "W"})

        self.assertEqual(len(simulation.roads["N"]["queue"]), 1)
        self.assertEqual(simulation.roads["N"]["total_departed"], 0)

    def test_service_rate_limits_departures(self):
        simulation = TrafficSimulation(
            arrival_rates={"N": 0, "S": 0, "E": 0, "W": 0},
            service_rate=2
        )

        simulation.roads["N"]["queue"].extend([0, 0, 0, 0])
        simulation.step({"N"})

        self.assertEqual(len(simulation.roads["N"]["queue"]), 2)
        self.assertEqual(simulation.roads["N"]["total_departed"], 2)

    def test_waiting_time_is_recorded(self):
        simulation = TrafficSimulation(
            arrival_rates={"N": 0, "S": 0, "E": 0, "W": 0}
        )

        simulation.roads["N"]["queue"].append(0)
        simulation.time = 5
        simulation.step({"N"})

        self.assertEqual(simulation.roads["N"]["total_waiting"], 5)

    def test_invalid_green_direction_rejected(self):
        simulation = TrafficSimulation()

        with self.assertRaises(ValueError):
            simulation.step({"INVALID"})

    def test_complete_signal_cycle_advances_time(self):
        simulation = TrafficSimulation(
            arrival_rates={"N": 0, "S": 0, "E": 0, "W": 0}
        )

        controller = TrafficSignalController(
            min_green=10,
            max_green=10,
            yellow_time=3,
            all_red_time=1
        )

        simulation.run_cycle(controller)

        self.assertEqual(simulation.time, 14)

    def test_same_seed_produces_same_arrivals(self):
        first = TrafficSimulation(seed=42)
        second = TrafficSimulation(seed=42)

        for _ in range(60):
            first.step()
            second.step()

        for direction in ["N", "S", "E", "W"]:
            self.assertEqual(
                first.roads[direction]["total_arrived"],
                second.roads[direction]["total_arrived"]
            )

    def test_departures_follow_fifo_order(self):
        simulation = TrafficSimulation(
            arrival_rates={"N": 0, "S": 0, "E": 0, "W": 0}
        )

        simulation.time = 10
        simulation.roads["N"]["queue"].extend([2, 5, 8])

        simulation.step({"N"})

        self.assertEqual(
            list(simulation.roads["N"]["queue"]),
            [5, 8]
        )

        self.assertEqual(
            simulation.roads["N"]["total_waiting"],
            8
        )

    def test_arrival_counts_never_become_negative(self):
        simulation = TrafficSimulation(seed=42)

        for _ in range(60):
            simulation.step()

        for direction in ["N", "S", "E", "W"]:
            self.assertGreaterEqual(
                simulation.roads[direction]["total_arrived"],
                0
            )


if __name__ == "__main__":
    unittest.main()
