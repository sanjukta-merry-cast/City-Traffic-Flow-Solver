
import unittest
import sympy as sp

from network import TrafficNetwork, Road
from validator import (
    verify_solution,
    check_nonnegative,
    check_capacity
)


class TestTrafficValidation(unittest.TestCase):

    def setUp(self):
        self.network = TrafficNetwork(
            junctions=["B"],
            boundary_nodes=["A", "C"],
            roads=[
                Road("R1", "A", "B", flow=50, capacity=100),
                Road("R2", "B", "C", flow=None, capacity=80)
            ]
        )

    def test_valid_equation_solution(self):
        A = sp.Matrix([[1, 1]])
        b = sp.Matrix([10])
        solution = sp.Matrix([4, 6])

        result = verify_solution(A, b, solution)

        self.assertTrue(result["verified"])

    def test_invalid_equation_solution(self):
        A = sp.Matrix([[1, 1]])
        b = sp.Matrix([10])
        solution = sp.Matrix([4, 5])

        result = verify_solution(A, b, solution)

        self.assertFalse(result["verified"])

    def test_negative_traffic_flow(self):
        values = {"x_R2": -10}

        result = check_nonnegative(self.network, values)

        self.assertFalse(result["physically_possible"])
        self.assertTrue(result["problems"])

    def test_nonnegative_traffic_flow(self):
        values = {"x_R2": 40}

        result = check_nonnegative(self.network, values)

        self.assertTrue(result["physically_possible"])
        self.assertEqual(result["problems"], [])

    def test_traffic_within_capacity(self):
        values = {"x_R2": 60}

        result = check_capacity(self.network, values)

        self.assertTrue(result["within_capacity"])

    def test_traffic_exceeds_capacity(self):
        values = {"x_R2": 100}

        result = check_capacity(self.network, values)

        self.assertFalse(result["within_capacity"])
        self.assertTrue(result["problems"])

    def test_symbolic_sign_is_undetermined_not_valid(self):
        x = sp.Symbol("x")
        result = check_nonnegative(self.network, {"x_R2": x})
        self.assertEqual(result["status"], "UNDETERMINED")
        self.assertIsNone(result["physically_possible"])
        self.assertTrue(result["undetermined"])

    def test_missing_unknown_flow_is_undetermined(self):
        result = check_nonnegative(self.network, {})
        self.assertEqual(result["status"], "UNDETERMINED")
        self.assertIsNone(result["physically_possible"])

    def test_symbolic_capacity_is_undetermined(self):
        x = sp.Symbol("x")
        result = check_capacity(self.network, {"x_R2": x})
        self.assertEqual(result["status"], "UNDETERMINED")
        self.assertIsNone(result["within_capacity"])

    def test_solution_vector_dimension_is_validated(self):
        with self.assertRaises(ValueError):
            verify_solution(
                sp.Matrix([[1, 1]]),
                sp.Matrix([10]),
                sp.Matrix([10])
            )


    def test_rejects_none_values(self):
        with self.assertRaises(ValueError):
            check_nonnegative(self.network, None)

    def test_rejects_non_dictionary_values(self):
        with self.assertRaises(ValueError):
            check_capacity(self.network, ["x_R2", 40])

    def test_flow_equal_to_capacity_is_valid(self):
        result = check_capacity(self.network, {"x_R2": 80})
        self.assertEqual(result["status"], "VALID")
        self.assertTrue(result["within_capacity"])

    def test_non_real_flow_is_invalid(self):
        result = check_nonnegative(self.network, {"x_R2": sp.I})
        self.assertEqual(result["status"], "INVALID")
        self.assertFalse(result["physically_possible"])

    def test_invalid_flow_expression_is_undetermined(self):
        result = check_nonnegative(self.network, {"x_R2": object()})
        self.assertEqual(result["status"], "UNDETERMINED")

    def test_symbolic_capacity_boundary_is_undetermined(self):
        x = sp.Symbol("x", real=True)
        result = check_capacity(self.network, {"x_R2": x})
        self.assertEqual(result["status"], "UNDETERMINED")
        self.assertIsNone(result["within_capacity"])


if __name__ == "__main__":
    unittest.main()
