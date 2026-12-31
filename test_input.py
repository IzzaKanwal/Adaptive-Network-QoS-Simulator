from simulator.input_handler import InputHandler

# Create input handler
handler = InputHandler()

# Load network flows from CSV
flows = handler.load_from_csv("data/sample_workload.csv")

# Display loaded flows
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

print("\nTotal flows loaded:", len(flows))