import sympy as sp


def _as_matrix(value, name):
    """Convert supported input to a SymPy matrix with a clear error."""
    try:
        return sp.Matrix(value)
    except (TypeError, ValueError, sp.SympifyError) as error:
        raise ValueError(f"{name} must be convertible to a SymPy matrix.") from error


def solve_traffic(A, b, variables):
    """Classify and solve A*x=b, validating dimensions before solving."""
    A = _as_matrix(A, "A")
    b = _as_matrix(b, "b")

    try:
        variables = list(variables)
    except (TypeError, ValueError) as error:
        raise ValueError("Variables must be provided as an iterable of SymPy Symbols.") from error

    if A.rows == 0 or A.cols == 0:
        raise ValueError("The coefficient matrix must have at least one row and column.")

    if b.shape != (A.rows, 1):
        raise ValueError("The constants matrix must be a column vector matching A's rows.")

    if len(variables) != A.cols:
        raise ValueError("The number of variables must match the columns of A.")

    if any(not isinstance(variable, sp.Symbol) for variable in variables):
        raise ValueError("Every variable must be a SymPy Symbol.")

    if len(set(variables)) != len(variables):
        raise ValueError("Variables must be unique.")

    rank_A = A.rank()
    rank_augmented = A.row_join(b).rank()
    number_of_variables = len(variables)

    if rank_A < rank_augmented:
        return {
            "status": "NO_SOLUTION",
            "message": "The traffic equations are inconsistent.",
            "values": None
        }

    if rank_A == number_of_variables:
        solution, _parameters = A.gauss_jordan_solve(b)
        solution = solution.applyfunc(sp.simplify)
        values = {
            str(variable): solution[i]
            for i, variable in enumerate(variables)
        }
        return {
            "status": "UNIQUE",
            "message": "Exactly one solution exists.",
            "values": values,
            "solution_vector": solution
        }

    solution_set = sp.linsolve((A, b), *variables)
    if solution_set is sp.EmptySet or not solution_set:
        return {
            "status": "NO_SOLUTION",
            "message": "The traffic equations are inconsistent.",
            "values": None
        }

    general_solution = next(iter(solution_set))
    return {
        "status": "INFINITE",
        "message": "Infinitely many solutions exist.",
        "values": {
            str(variable): sp.simplify(expression)
            for variable, expression in zip(variables, general_solution)
        }
    }
