from simulator.workload_generator import WorkloadGenerator
from simulator.engine import SimulationEngine


# Step 1: Generate random network flows
generator = WorkloadGenerator(seed=42)

flows = generator.generate_random_workload(5)


# Step 2: Create simulation engine
engine = SimulationEngine(
    capacity=20,
    flows=flows
)


# Step 3: Temporary policy for testing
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
print("\nRANDOM WORKLOAD INTEGRATION TEST\n")

print("Total generated flows:", len(flows))

print("Total simulation records:", len(results))

print("\nSimulation completed successfully.")