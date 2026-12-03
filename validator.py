import sympy as sp


def verify_solution(A, b, solution_vector):

    residual = A * solution_vector - b

    checks = [
        sp.simplify(value) == 0
        for value in residual
    ]

    return {
        "verified": all(checks),
        "residuals": list(residual),
        "individual_checks": checks
    }


def check_nonnegative(network, values):

    problems = []

    for road in network.roads:

        if road.flow is not None:
            flow = sp.sympify(road.flow)

        else:
            variable_name = f"x_{road.road_id}"

            if variable_name not in values:
                continue

            flow = sp.sympify(values[variable_name])

        if flow.is_negative is True:
            problems.append(
                f"Road {road.road_id} has negative traffic flow."
            )

    return {
        "physically_possible": len(problems) == 0,
        "problems": problems
    }


def check_capacity(network, values):

    problems = []

    for road in network.roads:

        if road.capacity is None:
            continue

        if road.flow is not None:
            flow = sp.sympify(road.flow)

        else:
            variable_name = f"x_{road.road_id}"

            if variable_name not in values:
                continue

            flow = sp.sympify(values[variable_name])

        excess = sp.simplify(flow - road.capacity)

        if excess.is_positive is True:
            problems.append(
                f"Road {road.road_id} exceeds its capacity "
                f"of {road.capacity} vehicles."
            )

    return {
        "within_capacity": len(problems) == 0,
        "problems": problems
    }