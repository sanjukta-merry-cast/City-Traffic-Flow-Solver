import unittest

from network import Road, TrafficNetwork, validate_network


class TestNetworkValidation(unittest.TestCase):

    def make_network(self):
        return TrafficNetwork(
            junctions=["J1"],
            boundary_nodes=["SOURCE", "DESTINATION"],
            roads=[
                Road("R1", "SOURCE", "J1", 10, 50),
                Road("R2", "J1", "DESTINATION", None, 50)
            ]
        )

    def test_valid_network(self):
        self.assertIsNone(validate_network(self.make_network()))

    def test_missing_junction(self):
        network = self.make_network()
        network.junctions = []

        with self.assertRaises(ValueError):
            validate_network(network)

    def test_duplicate_junctions(self):
        network = self.make_network()
        network.junctions = ["J1", "J1"]

        with self.assertRaises(ValueError):
            validate_network(network)

    def test_node_cannot_be_both_junction_and_boundary(self):
        network = self.make_network()
        network.boundary_nodes.append("J1")

        with self.assertRaises(ValueError):
            validate_network(network)

    def test_duplicate_road_ids(self):
        network = self.make_network()
        network.roads[1].road_id = "R1"

        with self.assertRaises(ValueError):
            validate_network(network)

    def test_no_roads(self):
        network = self.make_network()
        network.roads = []

        with self.assertRaises(ValueError):
            validate_network(network)

    def test_undefined_endpoint(self):
        network = self.make_network()
        network.roads[0].end = "UNKNOWN"

        with self.assertRaises(ValueError):
            validate_network(network)

    def test_self_loop_is_rejected(self):
        network = self.make_network()
        network.roads[0].end = network.roads[0].start

        with self.assertRaises(ValueError):
            validate_network(network)

    def test_negative_flow_is_rejected(self):
        network = self.make_network()
        network.roads[0].flow = -1

        with self.assertRaises(ValueError):
            validate_network(network)

    def test_boolean_flow_is_rejected(self):
        network = self.make_network()
        network.roads[0].flow = True

        with self.assertRaises(ValueError):
            validate_network(network)

    def test_negative_capacity_is_rejected(self):
        network = self.make_network()
        network.roads[0].capacity = -1

        with self.assertRaises(ValueError):
            validate_network(network)

    def test_boolean_capacity_is_rejected(self):
        network = self.make_network()
        network.roads[0].capacity = True

        with self.assertRaises(ValueError):
            validate_network(network)

    def test_empty_junction_name_is_rejected(self):
        network = self.make_network()
        network.junctions = [" "]

        with self.assertRaises(ValueError):
            validate_network(network)

    def test_empty_boundary_node_name_is_rejected(self):
        network = self.make_network()
        network.boundary_nodes.append("")

        with self.assertRaises(ValueError):
            validate_network(network)

    def test_non_string_junction_is_rejected(self):
        network = self.make_network()
        network.junctions = [123]

        with self.assertRaises(ValueError):
            validate_network(network)

    def test_empty_road_id_is_rejected(self):
        network = self.make_network()
        network.roads[0].road_id = " "

        with self.assertRaises(ValueError):
            validate_network(network)

    def test_non_road_object_is_rejected(self):
        network = self.make_network()
        network.roads[0] = "R1"

        with self.assertRaises(ValueError):
            validate_network(network)

    def test_non_string_road_endpoint_is_rejected(self):
        network = self.make_network()
        network.roads[0].start = 123

        with self.assertRaises(ValueError):
            validate_network(network)

    def test_non_list_junctions_are_rejected(self):
        network = self.make_network()
        network.junctions = "J1"

        with self.assertRaises(ValueError):
            validate_network(network)

    def test_non_list_roads_are_rejected(self):
        network = self.make_network()
        network.roads = "R1"

        with self.assertRaises(ValueError):
            validate_network(network)


if __name__ == "__main__":
    unittest.main()
