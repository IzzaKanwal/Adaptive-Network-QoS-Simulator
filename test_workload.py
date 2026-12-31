
from simulator.workload_generator import WorkloadGenerator

# Generate 5 random network flows
generator = WorkloadGenerator(seed=42)

flows = generator.generate_random_workload(5)

# Display generated flows
for flow in flows:

    print(
        "ID:", flow.flow_id,
        "| Application:", flow.application,
        "| Demand:", flow.demand,
        "| Priority:", flow.priority,
        "| Weight:", flow.weight,
        "| Arrival:", flow.arrival_time,
        "| Duration:", flow.duration
    )
