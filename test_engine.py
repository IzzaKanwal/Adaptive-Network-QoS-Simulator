from simulator.models import NetworkFlow
from simulator.engine import SimulationEngine

# Create network flows
flow1 = NetworkFlow(
    "F01", "Video Call", 8, 3, 5, 0, 3
)

flow2 = NetworkFlow(
    "F02", "Download", 15, 1, 1, 1, 2
)

# Temporary allocation policy for testing
def test_policy(capacity, active_flows):

    allocations = {}

    share = capacity / len(active_flows)

    for flow in active_flows:
        allocations[flow.flow_id] = min(
            share,
            flow.demand
        )

    return allocations

# Create simulation engine
engine = SimulationEngine(
    capacity=10,
    flows=[flow1, flow2]
)

# Run simulation
results = engine.run(test_policy)

# Display results
for result in results:

    print(
        "Time:", result["time"],
        "| Flow:", result["flow_id"],
        "| State:", result["state"],
        "| Demand:", result["demand"],
        "| Allocated:", result["allocated"],
        "| Unmet:", result["unmet_demand"]
    )