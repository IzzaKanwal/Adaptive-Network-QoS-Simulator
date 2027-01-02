"""
Metrics for the Adaptive Network QoS Simulator.

All calculations use the engine's one-second records.
Bandwidth values are Mbps. Therefore, summing Mbps across one-second
intervals gives Mbit delivered during the simulation.
"""

from collections import defaultdict
import math


def calculate_metrics(results, capacity):
    """Return overall, per-time and per-flow metrics from engine results."""
    if isinstance(capacity, bool) or not isinstance(capacity, (int, float)):
        raise ValueError("Capacity must be a number.")
    if not math.isfinite(capacity) or capacity <= 0:
        raise ValueError("Capacity must be positive and finite.")
    if not isinstance(results, list):
        raise ValueError("Results must be a list.")

    required = {"time", "flow_id", "state", "demand", "allocated"}
    by_time = defaultdict(list)
    by_flow = defaultdict(list)

    for row in results:
        if not isinstance(row, dict) or not required.issubset(row):
            raise ValueError("A result row is missing required fields.")
        demand = row["demand"]
        allocated = row["allocated"]
        if (isinstance(demand, bool) or not isinstance(demand, (int, float))
                or not math.isfinite(demand) or demand <= 0):
            raise ValueError("Demand must be positive and finite.")
        if (isinstance(allocated, bool) or not isinstance(allocated, (int, float))
                or not math.isfinite(allocated) or allocated < 0):
            raise ValueError("Allocation must be non-negative and finite.")
        if allocated > demand + 1e-7:
            raise ValueError("Allocation cannot exceed demand.")
        by_time[row["time"]].append(row)
        by_flow[row["flow_id"]].append(row)

    time_metrics = []
    total_allocated_mbps_seconds = 0.0
    total_capacity_mbps_seconds = 0.0
    total_unmet_mbps_seconds = 0.0
    fairness_values = []

    for time_value in sorted(by_time):
        rows = by_time[time_value]
        active = [r for r in rows if r["state"] == "Active"]
        allocated = sum(r["allocated"] for r in active)
        unmet = sum(max(0.0, r["demand"] - r["allocated"]) for r in active)
        utilization = allocated / capacity * 100.0

        # Jain fairness over normalized satisfaction of active flows only.
        satisfaction = [
            min(1.0, max(0.0, r["allocated"] / r["demand"]))
            for r in active if r["demand"] > 0
        ]
        if satisfaction:
            numerator = sum(satisfaction) ** 2
            denominator = len(satisfaction) * sum(x * x for x in satisfaction)
            fairness = numerator / denominator if denominator else 1.0
            fairness_values.append(fairness)
        else:
            fairness = None

        time_metrics.append({
            "time": time_value,
            "active_flows": len(active),
            "allocated_mbps": allocated,
            "utilization_percent": utilization,
            "unmet_demand_mbps": unmet,
            "jain_fairness": fairness,
        })
        total_allocated_mbps_seconds += allocated
        total_capacity_mbps_seconds += capacity
        total_unmet_mbps_seconds += unmet

    duration = len(time_metrics)
    total_demand_mbps_seconds = sum(
        r["demand"] for rows in by_time.values()
        for r in rows if r["state"] == "Active"
    )
    avg_throughput = (
        total_allocated_mbps_seconds / duration if duration else 0.0
    )
    avg_utilization = (
        total_allocated_mbps_seconds / total_capacity_mbps_seconds * 100.0
        if total_capacity_mbps_seconds else 0.0
    )
    demand_satisfaction = (
        total_allocated_mbps_seconds / total_demand_mbps_seconds
        if total_demand_mbps_seconds else 0.0
    )

    flow_metrics = []
    for flow_id, rows in sorted(by_flow.items()):
        active_rows = [r for r in rows if r["state"] == "Active"]
        demand_total = sum(r["demand"] for r in active_rows)
        allocated_total = sum(r["allocated"] for r in active_rows)
        unmet_total = sum(max(0.0, r["demand"] - r["allocated"])
                          for r in active_rows)
        flow_metrics.append({
            "flow_id": flow_id,
            "application": rows[0].get("application", flow_id),
            "active_seconds": len(active_rows),
            "demand_mbps_seconds": demand_total,
            "allocated_mbps_seconds": allocated_total,
            "average_allocated_mbps": (
                allocated_total / len(active_rows) if active_rows else 0.0
            ),
            "demand_satisfaction_percent": (
                allocated_total / demand_total * 100.0 if demand_total else 0.0
            ),
            "unmet_demand_mbps_seconds": unmet_total,
        })

    return {
        "summary": {
            "duration_seconds": duration,
            "average_throughput_mbps": avg_throughput,
            "total_data_delivered_mbit": total_allocated_mbps_seconds,
            "average_utilization_percent": avg_utilization,
            "overall_demand_satisfaction_percent": demand_satisfaction * 100.0,
            "average_jain_fairness": (
                sum(fairness_values) / len(fairness_values)
                if fairness_values else 0.0
            ),
            "total_unmet_demand_mbps_seconds": total_unmet_mbps_seconds,
        },
        "timeline": time_metrics,
        "flows": flow_metrics,
    }
