from simulator.event_logger import EventLogger

# Create logger
logger = EventLogger()

# Record simulation events
logger.log_event("Simulation started.")

logger.log_state_change(
    "F01",
    "Pending",
    "Active",
    0
)

logger.log_allocation(
    "F01",
    8,
    0
)

logger.log_state_change(
    "F01",
    "Active",
    "Finished",
    5
)

logger.log_event("Simulation completed.")

print("Event logging test completed successfully.")
print("Check logs/simulation.log for recorded events.")