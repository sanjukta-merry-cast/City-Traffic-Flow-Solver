
import unittest
from copy import deepcopy

from traffic_signal_controller import TrafficSignalController


class TestTrafficSignalController(unittest.TestCase):

    def setUp(self):
        self.controller = TrafficSignalController()

        self.equal_traffic = {
            "N": {"vehicles": 20, "capacity": 50, "waiting_time": 20},
            "S": {"vehicles": 20, "capacity": 50, "waiting_time": 20},
            "E": {"vehicles": 20, "capacity": 50, "waiting_time": 20},
            "W": {"vehicles": 20, "capacity": 50, "waiting_time": 20}
        }

    # PHASE SELECTION TESTS

    def test_equal_traffic_alternates_phases(self):
        first = self.controller.select_phase(self.equal_traffic)
        second = self.controller.select_phase(self.equal_traffic)

        self.assertEqual(first["phase"], "NORTH_SOUTH")
        self.assertEqual(second["phase"], "EAST_WEST")

    def test_higher_north_south_demand_gets_priority(self):
        traffic = deepcopy(self.equal_traffic)

        traffic["N"]["vehicles"] = 35
        traffic["S"]["vehicles"] = 25
        traffic["E"]["vehicles"] = 10
        traffic["W"]["vehicles"] = 8

        result = self.controller.select_phase(traffic)

        self.assertEqual(result["phase"], "NORTH_SOUTH")

    def test_higher_east_west_demand_gets_priority(self):
        traffic = deepcopy(self.equal_traffic)

        traffic["N"]["vehicles"] = 5
        traffic["S"]["vehicles"] = 8
        traffic["E"]["vehicles"] = 40
        traffic["W"]["vehicles"] = 35

        result = self.controller.select_phase(traffic)

        self.assertEqual(result["phase"], "EAST_WEST")

    # STARVATION AND FAIRNESS TESTS

    def test_north_south_starvation_prevention(self):
        traffic = deepcopy(self.equal_traffic)

        traffic["N"]["waiting_time"] = 130
        traffic["S"]["waiting_time"] = 40
        traffic["E"]["vehicles"] = 45
        traffic["W"]["vehicles"] = 45

        result = self.controller.select_phase(traffic)

        self.assertEqual(result["phase"], "NORTH_SOUTH")

    def test_east_west_starvation_prevention(self):
        traffic = deepcopy(self.equal_traffic)

        traffic["E"]["waiting_time"] = 140
        traffic["W"]["waiting_time"] = 40
        traffic["N"]["vehicles"] = 45
        traffic["S"]["vehicles"] = 45

        result = self.controller.select_phase(traffic)

        self.assertEqual(result["phase"], "EAST_WEST")

    def test_longest_wait_wins_when_both_phases_exceed_threshold(self):
        traffic = deepcopy(self.equal_traffic)

        traffic["N"]["waiting_time"] = 150
        traffic["E"]["waiting_time"] = 130

        result = self.controller.select_phase(traffic)

        self.assertEqual(result["phase"], "NORTH_SOUTH")

    def test_equal_waiting_times_alternate_when_both_exceed_threshold(self):
        traffic = deepcopy(self.equal_traffic)

        traffic["N"]["waiting_time"] = 150
        traffic["E"]["waiting_time"] = 150

        first = self.controller.select_phase(traffic)
        second = self.controller.select_phase(traffic)

        self.assertEqual(first["phase"], "NORTH_SOUTH")
        self.assertEqual(second["phase"], "EAST_WEST")

    # PRIORITY CALCULATION TESTS

    def test_zero_traffic_has_zero_priority(self):
        roads = [
            {"vehicles": 0, "capacity": 50, "waiting_time": 0},
            {"vehicles": 0, "capacity": 50, "waiting_time": 0}
        ]

        self.assertEqual(
            self.controller.calculate_priority(roads),
            0.0
        )

    def test_maximum_congestion_and_waiting_have_full_priority(self):
        roads = [
            {"vehicles": 50, "capacity": 50, "waiting_time": 120},
            {"vehicles": 50, "capacity": 50, "waiting_time": 120}
        ]

        self.assertAlmostEqual(
            self.controller.calculate_priority(roads),
            1.0
        )

    def test_individual_congestion_increases_phase_priority(self):
        normal_roads = [
            {"vehicles": 10, "capacity": 50, "waiting_time": 0},
            {"vehicles": 10, "capacity": 50, "waiting_time": 0}
        ]

        congested_roads = [
            {"vehicles": 50, "capacity": 50, "waiting_time": 0},
            {"vehicles": 0, "capacity": 50, "waiting_time": 0}
        ]

        normal_priority = self.controller.calculate_priority(normal_roads)
        congested_priority = self.controller.calculate_priority(
            congested_roads
        )

        self.assertGreater(congested_priority, normal_priority)

    def test_custom_wait_threshold_is_used_in_priority(self):
        controller = TrafficSignalController(
            max_wait_threshold=60
        )

        roads = [
            {"vehicles": 0, "capacity": 50, "waiting_time": 60},
            {"vehicles": 0, "capacity": 50, "waiting_time": 60}
        ]

        self.assertAlmostEqual(
            controller.calculate_priority(roads),
            0.4
        )

    # ADAPTIVE GREEN DURATION TESTS

    def test_green_duration_stays_within_limits(self):
        result = self.controller.select_phase(self.equal_traffic)

        self.assertGreaterEqual(result["green_duration"], 10)
        self.assertLessEqual(result["green_duration"], 60)

    def test_zero_priority_gets_minimum_green_duration(self):
        traffic = {
            "N": {"vehicles": 0, "capacity": 50, "waiting_time": 0},
            "S": {"vehicles": 0, "capacity": 50, "waiting_time": 0},
            "E": {"vehicles": 0, "capacity": 50, "waiting_time": 0},
            "W": {"vehicles": 0, "capacity": 50, "waiting_time": 0}
        }

        result = self.controller.select_phase(traffic)

        self.assertEqual(result["green_duration"], 10)

    def test_maximum_priority_gets_maximum_green_duration(self):
        traffic = {
            "N": {"vehicles": 50, "capacity": 50, "waiting_time": 120},
            "S": {"vehicles": 50, "capacity": 50, "waiting_time": 120},
            "E": {"vehicles": 0, "capacity": 50, "waiting_time": 0},
            "W": {"vehicles": 0, "capacity": 50, "waiting_time": 0}
        }

        result = self.controller.select_phase(traffic)

        self.assertEqual(result["phase"], "NORTH_SOUTH")
        self.assertEqual(result["green_duration"], 60)

    # INPUT VALIDATION TESTS

    def test_negative_vehicle_count_is_rejected(self):
        traffic = deepcopy(self.equal_traffic)
        traffic["N"]["vehicles"] = -5

        with self.assertRaises(ValueError):
            self.controller.select_phase(traffic)

    def test_zero_capacity_is_rejected(self):
        traffic = deepcopy(self.equal_traffic)
        traffic["N"]["capacity"] = 0

        with self.assertRaises(ValueError):
            self.controller.select_phase(traffic)

    def test_negative_waiting_time_is_rejected(self):
        traffic = deepcopy(self.equal_traffic)
        traffic["N"]["waiting_time"] = -10

        with self.assertRaises(ValueError):
            self.controller.select_phase(traffic)

    def test_missing_direction_is_rejected(self):
        traffic = deepcopy(self.equal_traffic)
        del traffic["N"]

        with self.assertRaises(ValueError):
            self.controller.select_phase(traffic)

    def test_missing_traffic_field_is_rejected(self):
        traffic = deepcopy(self.equal_traffic)
        del traffic["N"]["capacity"]

        with self.assertRaises(ValueError):
            self.controller.select_phase(traffic)

    def test_non_integer_vehicle_count_is_rejected(self):
        traffic = deepcopy(self.equal_traffic)
        traffic["N"]["vehicles"] = 10.5

        with self.assertRaises(ValueError):
            self.controller.select_phase(traffic)

    def test_invalid_controller_configuration_is_rejected(self):
        with self.assertRaises(ValueError):
            TrafficSignalController(min_green=0)

        with self.assertRaises(ValueError):
            TrafficSignalController(max_green=5, min_green=10)

        with self.assertRaises(ValueError):
            TrafficSignalController(max_wait_threshold=0)

    # SIGNAL STATE TESTS

    def test_signal_states_for_north_south(self):
        states = self.controller.get_signal_states("NORTH_SOUTH")

        self.assertEqual(states["N"], "GREEN")
        self.assertEqual(states["S"], "GREEN")
        self.assertEqual(states["E"], "RED")
        self.assertEqual(states["W"], "RED")

    def test_signal_states_for_east_west(self):
        states = self.controller.get_signal_states("EAST_WEST")

        self.assertEqual(states["N"], "RED")
        self.assertEqual(states["S"], "RED")
        self.assertEqual(states["E"], "GREEN")
        self.assertEqual(states["W"], "GREEN")

    def test_invalid_phase_is_rejected(self):
        with self.assertRaises(ValueError):
            self.controller.get_signal_states("INVALID")


if __name__ == "__main__":
    unittest.main(verbosity=2)
