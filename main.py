
from network import Road, TrafficNetwork
from equation_builder import build_equations
from solver import solve_traffic
from validator import (
    verify_solution,
    check_nonnegative,
    check_capacity
)


def get_names(message):
    """Read comma-separated node names."""

    values = input(message).strip()

    if not values:
        return []

    return [value.strip() for value in values.split(",")]


def create_network():

    print("\n--- TRAFFIC NETWORK INPUT ---")

    junctions = get_names(
        "Enter junction names (example: J1,J2): "
    )

    boundary_nodes = get_names(
        "Enter external nodes (example: SOURCE,DESTINATION): "
    )

    try:
        number_of_roads = int(
            input("Enter the number of roads: ")
        )
    except ValueError:
        raise ValueError("Number of roads must be an integer.")

    if number_of_roads <= 0:
        raise ValueError("At least one road is required.")

    roads = []

    for i in range(number_of_roads):

        print(f"\nEnter details for Road R{i + 1}")

        start = input("Starting node: ").strip()
        end = input("Ending node: ").strip()

        flow_input = input(
            "Known traffic count (enter ? if unknown): "
        ).strip()

        if flow_input == "?":
            flow = None
        else:
            try:
                flow = int(flow_input)
            except ValueError:
                raise ValueError(
                    "Traffic count must be an integer or ?."
                )

        capacity_input = input(
            "Maximum road capacity (enter ? if unknown): "
        ).strip()

        if capacity_input == "?":
            capacity = None
        else:
            try:
                capacity = int(capacity_input)
            except ValueError:
                raise ValueError(
                    "Road capacity must be an integer or ?."
                )

        roads.append(
            Road(
                f"R{i + 1}",
                start,
                end,
                flow,
                capacity
            )
        )

    return TrafficNetwork(
        junctions=junctions,
        roads=roads,
        boundary_nodes=boundary_nodes
    )


def main():

    print("\n===================================")
    print("      CITY TRAFFIC FLOW SOLVER")
    print("          DIGITAL DYNAMOS")
    print("===================================")

    try:

        # Step 1: Collect user input
        network = create_network()

        # Step 2: Generate equations
        A, b, variables, equations = build_equations(network)

        print("\n--- GENERATED EQUATIONS ---")

        for equation in equations:
            print(equation)

        # Step 3: Display matrices
        print("\n--- COEFFICIENT MATRIX ---")
        print(A)

        print("\n--- CONSTANT MATRIX ---")
        print(b)

        # Step 4: Solve equations
        result = solve_traffic(A, b, variables)

        print("\n--- SOLUTION RESULT ---")
        print(result["message"])

        # Step 5: Unique solution
        if result["status"] == "UNIQUE":

            print("\n--- UNKNOWN ROAD FLOWS ---")

            for road, value in result["values"].items():
                print(f"{road} = {value} vehicles")

            verification = verify_solution(
                A,
                b,
                result["solution_vector"]
            )

            physical = check_nonnegative(
                network,
                result["values"]
            )

            capacity_check = check_capacity(
                network,
                result["values"]
            )

            print("\n--- VERIFICATION ---")
            print(
                "Equations verified:",
                verification["verified"]
            )

            print("\n--- PHYSICAL VALIDATION ---")
            print(
                "Nonnegative flows:",
                physical["physically_possible"]
            )

            for problem in physical["problems"]:
                print(problem)

            print("\n--- ROAD CAPACITY VALIDATION ---")
            print(
                "Known road capacities respected:",
                capacity_check["within_capacity"]
            )

            for problem in capacity_check["problems"]:
                print(problem)

            for issue in physical["undetermined"]:
                print("Undetermined:", issue)

            for issue in capacity_check["undetermined"]:
                print("Undetermined:", issue)

            print("\n--- FINAL VALIDATION RESULT ---")

            if (
                not verification["verified"]
                or physical["status"] == "INVALID"
                or capacity_check["status"] == "INVALID"
            ):
                final_status = "INVALID"
            elif (
                physical["status"] == "UNDETERMINED"
                or capacity_check["status"] == "UNDETERMINED"
            ):
                final_status = "UNDETERMINED"
            else:
                final_status = "VALID"

            print("Overall result:", final_status)

        # Step 6: Infinite solutions
        elif result["status"] == "INFINITE":

            print("\n--- GENERAL SOLUTION ---")

            for road, expression in result["values"].items():
                print(f"{road} = {expression}")

            print(
                "\nMore information is needed to determine "
                "individual road flows."
            )

        # Step 7: No solution
        else:

            print(
                "\nNo solution exists. "
                "Check the traffic measurements."
            )

    except (ValueError, TypeError) as error:

        print("\nINPUT ERROR:", error)


if __name__ == "__main__":
    main()
