import sympy as sp


def _validate_values(values):
    """Ensure supplied traffic-flow values use the expected dictionary format."""
    if not isinstance(values, dict):
        raise ValueError("values must be provided as a dictionary.")


def verify_solution(A, b, solution_vector):
    """Check that a candidate vector satisfies A*x=b exactly."""
    try:
        A = sp.Matrix(A)
        b = sp.Matrix(b)
        solution_vector = sp.Matrix(solution_vector)
    except (TypeError, ValueError, sp.SympifyError) as error:
        raise ValueError("A, b and solution_vector must be valid matrices.") from error

    if A.rows == 0 or A.cols == 0:
        raise ValueError("A must have at least one row and column.")
    if b.shape != (A.rows, 1):
        raise ValueError("b must be a column vector matching A's rows.")
    if solution_vector.shape != (A.cols, 1):
        raise ValueError("The solution vector length must match A's columns.")

    residual = A * solution_vector - b
    checks = [sp.simplify(value) == 0 for value in residual]

    return {
        "verified": all(checks),
        "residuals": list(residual),
        "individual_checks": checks
    }


def _get_flow(road, values):
    """Return (flow, issue); issue is None when the flow is available."""
    if road.flow is not None:
        return sp.sympify(road.flow), None

    variable_name = f"x_{road.road_id}"
    if variable_name not in values:
        return None, f"Road {road.road_id} has no supplied flow value."

    try:
        return sp.sympify(values[variable_name]), None
    except (TypeError, ValueError, sp.SympifyError):
        return None, f"Road {road.road_id} has an invalid flow expression."


def check_nonnegative(network, values):
    """Classify each road flow as nonnegative, negative, or undetermined."""
    _validate_values(values)

    problems = []
    undetermined = []

    for road in network.roads:
        flow, issue = _get_flow(road, values)
        if issue:
            undetermined.append(issue)
            continue

        if flow.is_real is False:
            problems.append(f"Road {road.road_id} has a non-real traffic flow.")
        elif flow.is_nonnegative is False:
            problems.append(f"Road {road.road_id} has negative traffic flow.")
        elif flow.is_nonnegative is None:
            undetermined.append(
                f"Cannot determine whether traffic flow on road {road.road_id} is non-negative."
            )

    status = "INVALID" if problems else (
        "UNDETERMINED" if undetermined else "VALID"
    )

    return {
        "status": status,
        "physically_possible": True if status == "VALID" else (
            False if status == "INVALID" else None
        ),
        "problems": problems,
        "undetermined": undetermined
    }


def check_capacity(network, values):
    """Classify each known road flow against its configured capacity."""
    _validate_values(values)

    problems = []
    undetermined = []

    for road in network.roads:
        if road.capacity is None:
            continue

        flow, issue = _get_flow(road, values)
        if issue:
            undetermined.append(issue)
            continue

        if flow.is_real is False:
            problems.append(f"Road {road.road_id} has a non-real traffic flow.")
            continue

        excess = sp.simplify(flow - road.capacity)

        if excess.is_positive is True:
            problems.append(
                f"Road {road.road_id} exceeds its capacity "
                f"of {road.capacity} vehicles."
            )
        elif excess.is_positive is None:
            undetermined.append(
                f"Cannot determine whether traffic flow on road {road.road_id} "
                f"exceeds its capacity of {road.capacity} vehicles."
            )

    status = "INVALID" if problems else (
        "UNDETERMINED" if undetermined else "VALID"
    )

    return {
        "status": status,
        "within_capacity": True if status == "VALID" else (
            False if status == "INVALID" else None
        ),
        "problems": problems,
        "undetermined": undetermined
    }
