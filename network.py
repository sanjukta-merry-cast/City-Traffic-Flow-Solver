from dataclasses import dataclass
from typing import Optional


@dataclass
class Road:
    road_id: str
    start: str
    end: str
    flow: Optional[int] = None
    capacity: Optional[int] = None


@dataclass
class TrafficNetwork:
    junctions: list
    roads: list
    boundary_nodes: list


def _validate_names(names, label, allow_empty=False):
    if not isinstance(names, list):
        raise ValueError(f"{label} must be provided as a list.")

    if not allow_empty and not names:
        raise ValueError(f"At least one {label[:-1].lower()} is required.")

    for name in names:
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"Every {label[:-1].lower()} must be a non-empty string.")

    if len(set(names)) != len(names):
        raise ValueError(f"Duplicate {label.lower()} found.")


def validate_network(network):
    """Check whether the traffic network structure and values are valid."""

    if not isinstance(network, TrafficNetwork):
        raise ValueError("network must be a TrafficNetwork instance.")

    _validate_names(network.junctions, "Junctions")
    _validate_names(network.boundary_nodes, "Boundary nodes", allow_empty=True)

    all_nodes = set(network.junctions) | set(network.boundary_nodes)

    if len(all_nodes) != len(network.junctions) + len(network.boundary_nodes):
        raise ValueError("A node cannot be both a junction and a boundary node.")

    if not isinstance(network.roads, list):
        raise ValueError("Roads must be provided as a list.")

    if not network.roads:
        raise ValueError("At least one road is required.")

    road_ids = []

    for road in network.roads:
        if not isinstance(road, Road):
            raise ValueError("Every road must be a Road instance.")

        if not isinstance(road.road_id, str) or not road.road_id.strip():
            raise ValueError("Every road must have a non-empty string ID.")

        road_ids.append(road.road_id)

    if len(road_ids) != len(set(road_ids)):
        raise ValueError("Road IDs must be unique.")

    for road in network.roads:
        if not isinstance(road.start, str) or not isinstance(road.end, str):
            raise ValueError(f"Road {road.road_id} endpoints must be strings.")

        if not road.start.strip() or not road.end.strip():
            raise ValueError(f"Road {road.road_id} endpoints cannot be empty.")

        if road.start not in all_nodes or road.end not in all_nodes:
            raise ValueError(
                f"Road {road.road_id} has an undefined endpoint."
            )

        if road.start == road.end:
            raise ValueError(
                f"Road {road.road_id} cannot start and end at the same node."
            )

        if road.flow is not None:
            if not isinstance(road.flow, int) or isinstance(road.flow, bool):
                raise ValueError(
                    f"Known flow for {road.road_id} must be an integer."
                )

            if road.flow < 0:
                raise ValueError(
                    f"Traffic flow cannot be negative on {road.road_id}."
                )

        if road.capacity is not None:
            if not isinstance(road.capacity, int) or isinstance(road.capacity, bool):
                raise ValueError(
                    f"Capacity for {road.road_id} must be an integer."
                )

            if road.capacity < 0:
                raise ValueError(
                    f"Capacity cannot be negative on {road.road_id}."
                )
