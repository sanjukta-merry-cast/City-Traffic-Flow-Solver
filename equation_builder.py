
import sympy as sp
from network import validate_network


def build_equations(network):
    validate_network(network)

    unknown_roads = [
        road for road in network.roads
        if road.flow is None
    ]

    if not unknown_roads:
        raise ValueError("At least one unknown road flow is required.")

    variables = {
        road.road_id: sp.Symbol(f"x_{road.road_id}")
        for road in unknown_roads
    }

    matrix_rows = []
    constants = []
    equations = []

    for junction in network.junctions:

        incoming = [
            road for road in network.roads
            if road.end == junction
        ]

        outgoing = [
            road for road in network.roads
            if road.start == junction
        ]

        known_balance = sum(
            road.flow for road in incoming
            if road.flow is not None
        ) - sum(
            road.flow for road in outgoing
            if road.flow is not None
        )

        row = []

        for road in unknown_roads:
            coefficient = 0

            if road.end == junction:
                coefficient += 1

            if road.start == junction:
                coefficient -= 1

            row.append(coefficient)

        matrix_rows.append(row)
        constants.append(-known_balance)

        incoming_expression = sum(
            variables[road.road_id] if road.flow is None
            else road.flow
            for road in incoming
        )

        outgoing_expression = sum(
            variables[road.road_id] if road.flow is None
            else road.flow
            for road in outgoing
        )

        equations.append(
            sp.Eq(incoming_expression, outgoing_expression)
        )

    A = sp.Matrix(matrix_rows)
    b = sp.Matrix(constants)

    return A, b, list(variables.values()), equations
