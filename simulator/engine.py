
import math

from simulator.models import FlowState
from simulator.event_logger import EventLogger

class SimulationEngine:

    def __init__(self, capacity, flows):

        self.capacity = capacity
        self.flows = flows
        self.current_time = 0
        self.results = []

        self.logger = EventLogger()

    def validate_configuration(self):

        # Validate network capacity
        if (
            isinstance(self.capacity, bool)
            or not isinstance(self.capacity, (int, float))
            or not math.isfinite(self.capacity)
            or self.capacity <= 0
        ):
            raise ValueError(
                "Network capacity must be a positive finite number."
            )

        # Validate flow collection
        if not isinstance(self.flows, list):
            raise ValueError("Flows must be provided as a list.")

        # Validate individual flows
        flow_ids = set()

        for flow in self.flows:

            if not isinstance(flow, type(self.flows[0])):
                raise ValueError("Invalid network flow object.")

            if flow.flow_id in flow_ids:
                raise ValueError(
                    f"Duplicate flow ID: {flow.flow_id}"
                )

            flow_ids.add(flow.flow_id)

            if (
                isinstance(flow.demand, bool)
                or not isinstance(flow.demand, (int, float))
                or not math.isfinite(flow.demand)
                or flow.demand <= 0
            ):
                raise ValueError(
                    f"Invalid demand for flow {flow.flow_id}."
                )

    def run(self, allocation_policy):

        # Reset engine before every new run
        self.current_time = 0
        self.results = []

        self.logger.log_event("Simulation started.")

        try:

            self.validate_configuration()

            # Handle empty workload
            if not self.flows:
                self.logger.log_event(
                    "Simulation completed: No flows."
                )
                return []

            # Reset all flow states
            for flow in self.flows:
                flow.state = FlowState.PENDING
                flow.allocated_bandwidth = 0.0

            simulation_end = max(
                flow.arrival_time + flow.duration
                for flow in self.flows
            )

            while self.current_time < simulation_end:

                active_flows = []

                # Step 1: Update flow states
                for flow in self.flows:

                    old_state = flow.state

                    flow.update_state(self.current_time)

                    new_state = flow.state

                    flow.allocated_bandwidth = 0.0

                    if old_state != new_state:

                        self.logger.log_state_change(
                            flow.flow_id,
                            old_state.value,
                            new_state.value,
                            self.current_time
                        )

                    if flow.state == FlowState.ACTIVE:
                        active_flows.append(flow)

                # Step 2: Allocate bandwidth
                if active_flows:

                    allocations = allocation_policy(
                        self.capacity,
                        active_flows
                    )

                    if not isinstance(allocations, dict):
                        raise ValueError(
                            "Policy must return a dictionary."
                        )

                    total_allocated = 0.0

                    # Step 3: Validate allocations
                    for flow in active_flows:

                        allocated = allocations.get(
                            flow.flow_id, 0.0
                        )

                        if (
                            isinstance(allocated, bool)
                            or not isinstance(allocated, (int, float))
                            or not math.isfinite(allocated)
                        ):
                            raise ValueError(
                                f"Invalid allocation for {flow.flow_id}."
                            )

                        if allocated < 0:
                            raise ValueError(
                                "Negative bandwidth allocation."
                            )

                        if allocated > flow.demand:
                            raise ValueError(
                                "Allocation exceeds flow demand."
                            )

                        total_allocated += allocated

                    if total_allocated > self.capacity + 0.000001:
                        raise ValueError(
                            "Total allocation exceeds network capacity."
                        )

                    # Step 4: Store allocations and log them
                    for flow in active_flows:

                        flow.allocated_bandwidth = allocations.get(
                            flow.flow_id, 0.0
                        )

                        self.logger.log_allocation(
                            flow.flow_id,
                            flow.allocated_bandwidth,
                            self.current_time
                        )

                # Step 5: Record simulation results
                for flow in self.flows:

                    self.results.append({
                        "time": self.current_time,
                        "flow_id": flow.flow_id,
                        "state": flow.state.value,
                        "demand": flow.demand,
                        "allocated": flow.allocated_bandwidth,
                        "unmet_demand": flow.unmet_demand()
                    })

                # Step 6: Advance simulation time
                self.current_time += 1

            self.logger.log_event("Simulation completed.")

            return self.results

        except Exception as error:

            self.logger.log_error(
                f"Simulation failed: {error}"
            )

            raise