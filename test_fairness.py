import unittest

from traffic_signal_controller import TrafficSignalController


class TestTrafficFairness(unittest.TestCase):

    def setUp(self):
        self.controller = TrafficSignalController()

    def make_traffic(
        self,
        n_vehicles=0,
        s_vehicles=0,
        e_vehicles=0,
        w_vehicles=0,
        n_wait=0,
        s_wait=0,
        e_wait=0,
        w_wait=0
    ):
        return {
            "N": {
                "vehicles": n_vehicles,
                "capacity": 50,
                "waiting_time": n_wait
            },
            "S": {
                "vehicles": s_vehicles,
                "capacity": 50,
                "waiting_time": s_wait
            },
            "E": {
                "vehicles": e_vehicles,
                "capacity": 50,
                "waiting_time": e_wait
            },
            "W": {
                "vehicles": w_vehicles,
                "capacity": 50,
                "waiting_time": w_wait
            }
        }

    def test_all_directions_receive_green_over_repeated_cycles(self):
        traffic = self.make_traffic(
            n_vehicles=20,
            s_vehicles=20,
            e_vehicles=20,
            w_vehicles=20
        )

        selected_phases = []

        for _ in range(20):
            decision = self.controller.select_phase(traffic)
            selected_phases.append(decision["phase"])

        self.assertIn("NORTH_SOUTH", selected_phases)
        self.assertIn("EAST_WEST", selected_phases)

    def test_overdue_north_south_phase_gets_priority(self):
        traffic = self.make_traffic(
            n_vehicles=30,
            s_vehicles=10,
            e_vehicles=10,
            w_vehicles=10,
            n_wait=150,
            s_wait=20,
            e_wait=10,
            w_wait=10
        )

        decision = self.controller.select_phase(traffic)

        self.assertEqual(
            decision["phase"],
            "NORTH_SOUTH"
        )

    def test_overdue_east_west_phase_gets_priority(self):
        traffic = self.make_traffic(
            n_vehicles=10,
            s_vehicles=10,
            e_vehicles=30,
            w_vehicles=10,
            n_wait=10,
            s_wait=10,
            e_wait=150,
            w_wait=20
        )

        decision = self.controller.select_phase(traffic)

        self.assertEqual(
            decision["phase"],
            "EAST_WEST"
        )

    def test_longest_wait_wins_when_both_phases_are_overdue(self):
        traffic = self.make_traffic(
            n_wait=180,
            s_wait=30,
            e_wait=140,
            w_wait=20
        )

        decision = self.controller.select_phase(traffic)

        self.assertEqual(
            decision["phase"],
            "NORTH_SOUTH"
        )

    def test_equal_overdue_waits_alternate_phases(self):
        traffic = self.make_traffic(
            n_wait=150,
            s_wait=20,
            e_wait=150,
            w_wait=20
        )

        first = self.controller.select_phase(traffic)
        second = self.controller.select_phase(traffic)

        self.assertNotEqual(
            first["phase"],
            second["phase"]
        )

    def test_high_north_congestion_does_not_hide_south_wait(self):
        traffic = self.make_traffic(
            n_vehicles=45,
            s_vehicles=2,
            e_vehicles=5,
            w_vehicles=5,
            n_wait=10,
            s_wait=150,
            e_wait=10,
            w_wait=10
        )

        decision = self.controller.select_phase(traffic)

        self.assertEqual(
            decision["phase"],
            "NORTH_SOUTH"
        )

    def test_high_east_congestion_does_not_hide_west_wait(self):
        traffic = self.make_traffic(
            n_vehicles=5,
            s_vehicles=5,
            e_vehicles=45,
            w_vehicles=2,
            n_wait=10,
            s_wait=10,
            e_wait=10,
            w_wait=150
        )

        decision = self.controller.select_phase(traffic)

        self.assertEqual(
            decision["phase"],
            "EAST_WEST"
        )

    def test_green_duration_stays_within_configured_limits(self):
        traffic = self.make_traffic(
            n_vehicles=50,
            s_vehicles=50,
            e_vehicles=50,
            w_vehicles=50,
            n_wait=200,
            s_wait=200,
            e_wait=200,
            w_wait=200
        )

        decision = self.controller.select_phase(traffic)

        self.assertGreaterEqual(
            decision["green_duration"],
            self.controller.min_green
        )

        self.assertLessEqual(
            decision["green_duration"],
            self.controller.max_green
        )

    def test_empty_traffic_does_not_produce_invalid_green_duration(self):
        traffic = self.make_traffic()

        decision = self.controller.select_phase(traffic)

        self.assertGreaterEqual(
            decision["green_duration"],
            self.controller.min_green
        )

        self.assertLessEqual(
            decision["green_duration"],
            self.controller.max_green
        )


if __name__ == "__main__":
    unittest.main()