from dataclasses import dataclass
from enum import Enum

class FlowState(Enum):
    PENDING = "Pending"
    ACTIVE = "Active"
    FINISHED = "Finished"

@dataclass
class NetworkFlow:
    flow_id: str
    application: str
    demand: float
    priority: int
    weight: float
    arrival_time: int
    duration: int

    allocated_bandwidth: float = 0.0
    state: FlowState = FlowState.PENDING

    def update_state(self, current_time):
        if current_time < self.arrival_time:
            self.state = FlowState.PENDING

        elif current_time < self.arrival_time + self.duration:
            self.state = FlowState.ACTIVE

        else:
            self.state = FlowState.FINISHED

        return self.state

    def unmet_demand(self):
        return max(0.0, self.demand - self.allocated_bandwidth)