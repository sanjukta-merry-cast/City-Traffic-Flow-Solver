
import sympy as sp


def solve_traffic(A, b, variables):

    if A.cols == 0:
        raise ValueError("No unknown variables were provided.")

    rank_A = A.rank()

    augmented = A.row_join(b)

    rank_augmented = augmented.rank()

    number_of_variables = len(variables)

    # CASE 1: No solution
    if rank_A < rank_augmented:

        return {
            "status": "NO_SOLUTION",
            "message": "The traffic equations are inconsistent.",
            "values": None
        }

    # CASE 2: Unique solution
    if rank_A == number_of_variables:

        solution, parameters = A.gauss_jordan_solve(b)

        values = {
            str(variable): sp.simplify(solution[i])
            for i, variable in enumerate(variables)
        }

        return {
            "status": "UNIQUE",
            "message": "Exactly one solution exists.",
            "values": values,
            "solution_vector": solution
        }

    # CASE 3: Infinitely many solutions
    solution_set = sp.linsolve((A, b), *variables)

    general_solution = next(iter(solution_set))

    return {
        "status": "INFINITE",
        "message": "Infinitely many solutions exist.",
        "values": {
            str(variable): expression
            for variable, expression
            in zip(variables, general_solution)
        }
    }
