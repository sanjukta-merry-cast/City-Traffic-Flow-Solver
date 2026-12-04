
import unittest
import sympy as sp

from solver import solve_traffic
from validator import verify_solution


class TestTrafficSolver(unittest.TestCase):

    def test_unique_solution(self):

        A = sp.Matrix([
            [1, 1],
            [1, -1]
        ])

        b = sp.Matrix([10, 2])

        variables = [
            sp.Symbol("x"),
            sp.Symbol("y")
        ]

        result = solve_traffic(A, b, variables)

        self.assertEqual(result["status"], "UNIQUE")
        self.assertEqual(result["values"]["x"], 6)
        self.assertEqual(result["values"]["y"], 4)

        verification = verify_solution(
            A,
            b,
            result["solution_vector"]
        )

        self.assertTrue(verification["verified"])

    def test_no_solution(self):

        A = sp.Matrix([
            [1, 1],
            [1, 1]
        ])

        b = sp.Matrix([10, 20])

        variables = [
            sp.Symbol("x"),
            sp.Symbol("y")
        ]

        result = solve_traffic(A, b, variables)

        self.assertEqual(result["status"], "NO_SOLUTION")

    def test_infinite_solutions(self):

        A = sp.Matrix([
            [1, 1]
        ])

        b = sp.Matrix([10])

        variables = [
            sp.Symbol("x"),
            sp.Symbol("y")
        ]

        result = solve_traffic(A, b, variables)

        self.assertEqual(result["status"], "INFINITE")

    def test_negative_solution_is_mathematically_valid(self):

        A = sp.Matrix([[1]])
        b = sp.Matrix([-5])

        variables = [sp.Symbol("x")]

        result = solve_traffic(A, b, variables)

        self.assertEqual(result["status"], "UNIQUE")
        self.assertEqual(result["values"]["x"], -5)

    def test_rejects_mismatched_matrix_dimensions(self):
        with self.assertRaises(ValueError):
            solve_traffic(
                sp.Matrix([[1, 2], [3, 4]]),
                sp.Matrix([1]),
                [sp.Symbol("x"), sp.Symbol("y")]
            )

    def test_rejects_variable_count_mismatch(self):
        with self.assertRaises(ValueError):
            solve_traffic(
                sp.Matrix([[1, 2]]),
                sp.Matrix([3]),
                [sp.Symbol("x")]
            )

    def test_rejects_duplicate_variables(self):
        x = sp.Symbol("x")
        with self.assertRaises(ValueError):
            solve_traffic(sp.Matrix([[1, 1]]), sp.Matrix([2]), [x, x])

    def test_rejects_empty_matrix(self):
        with self.assertRaises(ValueError):
            solve_traffic(sp.zeros(0, 1), sp.zeros(0, 1), [sp.Symbol("x")])


    def test_rejects_none_variables(self):
        with self.assertRaises(ValueError):
            solve_traffic(sp.Matrix([[1]]), sp.Matrix([5]), None)

    def test_rejects_non_iterable_variables(self):
        with self.assertRaises(ValueError):
            solve_traffic(sp.Matrix([[1]]), sp.Matrix([5]), 123)

    def test_rejects_non_symbol_variables(self):
        with self.assertRaises(ValueError):
            solve_traffic(sp.Matrix([[1]]), sp.Matrix([5]), ["x"])


if __name__ == "__main__":
    unittest.main()
