from simulator.input_handler import InputHandler
from simulator.engine import SimulationEngine


# Step 1: Load flows from CSV
handler = InputHandler()

flows = handler.load_from_csv("data/sample_workload.csv")


# Step 2: Create simulation engine
engine = SimulationEngine(
    capacity=20,
    flows=flows
)


# Step 3: Temporary policy for integration testing
def test_policy(capacity, active_flows):

    allocations = {}

    remaining_capacity = capacity

    for flow in active_flows:

        allocated = min(
            flow.demand,
            remaining_capacity
        )

        allocations[flow.flow_id] = allocated

        remaining_capacity -= allocated

    return allocations


# Step 4: Run simulation
results = engine.run(test_policy)


# Step 5: Display results
print("\nCSV INTEGRATION TEST RESULTS\n")

for result in results:

    print(
        "Time:", result["time"],
        "| Flow:", result["flow_id"],
        "| State:", result["state"],
        "| Demand:", result["demand"],
        "| Allocated:", result["allocated"],
        "| Unmet:", result["unmet_demand"]
    )


print("\nTotal simulation records:", len(results))
print("CSV integration test completed successfully.")