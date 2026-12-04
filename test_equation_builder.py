import unittest
import sympy as sp

from network import Road, TrafficNetwork
from equation_builder import build_equations
from solver import solve_traffic


class TestEquationBuilder(unittest.TestCase):

    def make_network(self):
        return TrafficNetwork(
            junctions=["J1", "J2"],
            boundary_nodes=["SOURCE", "DESTINATION"],
            roads=[
                Road("R1", "SOURCE", "J1", flow=10),
                Road("R2", "J1", "J2", flow=None),
                Road("R3", "J1", "DESTINATION", flow=None),
                Road("R4", "J2", "DESTINATION", flow=4)
            ]
        )

    def test_generates_correct_matrix_and_constants(self):
        A, b, variables, equations = build_equations(
            self.make_network()
        )

        expected_A = sp.Matrix([
            [-1, -1],
            [1, 0]
        ])

        expected_b = sp.Matrix([-10, 4])

        self.assertEqual(A, expected_A)
        self.assertEqual(b, expected_b)
        self.assertEqual(len(variables), 2)
        self.assertEqual(len(equations), 2)

    def test_generated_equations_produce_correct_flows(self):
        A, b, variables, equations = build_equations(
            self.make_network()
        )

        result = solve_traffic(A, b, variables)

        self.assertEqual(result["status"], "UNIQUE")
        self.assertEqual(result["values"]["x_R2"], 4)
        self.assertEqual(result["values"]["x_R3"], 6)

    def test_unknown_variables_have_correct_names(self):
        A, b, variables, equations = build_equations(
            self.make_network()
        )

        self.assertEqual(
            [str(variable) for variable in variables],
            ["x_R2", "x_R3"]
        )

    def test_rejects_network_without_unknown_flows(self):
        network = TrafficNetwork(
            junctions=["J1"],
            boundary_nodes=["SOURCE", "DESTINATION"],
            roads=[
                Road("R1", "SOURCE", "J1", flow=10),
                Road("R2", "J1", "DESTINATION", flow=10)
            ]
        )

        with self.assertRaises(ValueError):
            build_equations(network)

    def test_rejects_invalid_network(self):
        network = self.make_network()
        network.roads[0].end = "UNKNOWN"

        with self.assertRaises(ValueError):
            build_equations(network)


if __name__ == "__main__":
    unittest.main()
