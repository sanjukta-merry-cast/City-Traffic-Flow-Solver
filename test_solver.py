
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


if __name__ == "__main__":
    unittest.main()
