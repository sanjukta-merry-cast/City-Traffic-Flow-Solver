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


def validate_network(network):
    """Check whether the network structure is valid."""

    if not network.junctions:
        raise ValueError("At least one junction is required.")

    if len(set(network.junctions)) != len(network.junctions):
        raise ValueError("Duplicate junction names found.")

    all_nodes = set(network.junctions) | set(network.boundary_nodes)

    if len(all_nodes) != len(network.junctions) + len(network.boundary_nodes):
        raise ValueError("A node cannot be both a junction and a boundary node.")

    road_ids = [road.road_id for road in network.roads]

    if len(road_ids) != len(set(road_ids)):
        raise ValueError("Road IDs must be unique.")

    if not network.roads:
        raise ValueError("At least one road is required.")

    for road in network.roads:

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