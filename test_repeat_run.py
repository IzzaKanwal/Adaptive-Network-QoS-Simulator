
from simulator.models import NetworkFlow
from simulator.engine import SimulationEngine

flow = NetworkFlow(
    "F01", "Video Call", 8, 3, 5, 0, 3
)

def test_policy(capacity, active_flows):

    allocations = {}

    for item in active_flows:
        allocations[item.flow_id] = min(
            item.demand,
            capacity / len(active_flows)
        )

    return allocations

engine = SimulationEngine(
    capacity=10,
    flows=[flow]
)

# First simulation
first_results = engine.run(test_policy)

# Second simulation using the same engine
second_results = engine.run(test_policy)

print("First run records:", len(first_results))
print("Second run records:", len(second_results))

if first_results == second_results:
    print("Repeatability test passed.")
else:
    print("Repeatability test failed.")