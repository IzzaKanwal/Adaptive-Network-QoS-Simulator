
import random

from simulator.models import NetworkFlow

class WorkloadGenerator:

    def __init__(self, seed=None):
        self.random = random.Random(seed)

    def generate_random_workload(self, number_of_flows):

        if not isinstance(number_of_flows, int) or isinstance(number_of_flows, bool):
            raise ValueError("Number of flows must be an integer.")

        if number_of_flows <= 0:
            raise ValueError("Number of flows must be greater than zero.")

        applications = [
            "Video Call",
            "Video Streaming",
            "Download",
            "Web Browsing",
            "Online Gaming"
        ]

        flows = []

        for i in range(number_of_flows):

            flow = NetworkFlow(
                flow_id=f"F{i + 1:02d}",
                application=self.random.choice(applications),
                demand=self.random.randint(2, 20),
                priority=self.random.randint(1, 3),
                weight=self.random.randint(1, 5),
                arrival_time=self.random.randint(0, 10),
                duration=self.random.randint(2, 10)
            )

            flows.append(flow)

        return flows