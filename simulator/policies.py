"""
Bandwidth allocation policies for Adaptive Network QoS Simulator.
"""

import math


def _validate_inputs(capacity, active_flows):

    if (
        isinstance(capacity, bool)
        or not isinstance(capacity, (int, float))
        or not math.isfinite(capacity)
        or capacity < 0
    ):
        raise ValueError("Capacity must be a non-negative finite number.")

    if not isinstance(active_flows, list):
        raise ValueError("Active flows must be a list.")

    flow_ids = set()

    for flow in active_flows:

        if flow.flow_id in flow_ids:
            raise ValueError("Duplicate flow ID.")

        flow_ids.add(flow.flow_id)

        if (
            isinstance(flow.demand, bool)
            or not isinstance(flow.demand, (int, float))
            or not math.isfinite(flow.demand)
            or flow.demand < 0
        ):
            raise ValueError("Invalid flow demand.")

        if (
            isinstance(flow.weight, bool)
            or not isinstance(flow.weight, (int, float))
            or not math.isfinite(flow.weight)
            or flow.weight <= 0
        ):
            raise ValueError("Invalid flow weight.")

        if (
            isinstance(flow.priority, bool)
            or not isinstance(flow.priority, int)
            or flow.priority not in (1, 2, 3)
        ):
            raise ValueError("Priority must be 1, 2, or 3.")


def _progressive_allocation(capacity, flows, use_weights=False):

    allocations = {flow.flow_id: 0.0 for flow in flows}
    remaining = capacity
    epsilon = 1e-9

    while remaining > epsilon:

        eligible = [
            flow for flow in flows
            if flow.demand - allocations[flow.flow_id] > epsilon
        ]

        if not eligible:
            break

        if use_weights:
            total_weight = sum(flow.weight for flow in eligible)
            shares = {
                flow.flow_id: remaining * flow.weight / total_weight
                for flow in eligible
            }
        else:
            share = remaining / len(eligible)
            shares = {
                flow.flow_id: share
                for flow in eligible
            }

        distributed = 0.0

        for flow in eligible:

            available = flow.demand - allocations[flow.flow_id]
            amount = min(shares[flow.flow_id], available)

            allocations[flow.flow_id] += amount
            distributed += amount

        remaining -= distributed

        if distributed <= epsilon:
            break

    return allocations


def equal_share(capacity, active_flows):
    """Equal bandwidth sharing with demand-based redistribution."""

    _validate_inputs(capacity, active_flows)

    return _progressive_allocation(
        capacity,
        active_flows,
        use_weights=False
    )


def priority_based(capacity, active_flows):
    """Allocate bandwidth to higher-priority flows first."""

    _validate_inputs(capacity, active_flows)

    allocations = {
        flow.flow_id: 0.0
        for flow in active_flows
    }

    remaining = capacity

    ordered_flows = sorted(
        active_flows,
        key=lambda flow: (-flow.priority, flow.flow_id)
    )

    for flow in ordered_flows:

        amount = min(flow.demand, remaining)

        allocations[flow.flow_id] = amount
        remaining -= amount

        if remaining <= 0:
            break

    return allocations


def weighted_fair_sharing(capacity, active_flows):
    """Weighted proportional sharing with demand-based redistribution."""

    _validate_inputs(capacity, active_flows)

    return _progressive_allocation(
        capacity,
        active_flows,
        use_weights=True
    )


equal_share_policy = equal_share
priority_based_policy = priority_based
weighted_fair_policy = weighted_fair_sharing
