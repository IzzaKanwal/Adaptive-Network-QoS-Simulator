import logging
import os


class EventLogger:

    def __init__(self, log_file="logs/simulation.log"):

        # Create logs directory if it does not exist
        os.makedirs(os.path.dirname(log_file), exist_ok=True)

        self.logger = logging.getLogger("NetworkSimulator")
        self.logger.setLevel(logging.INFO)

        # Avoid duplicate handlers
        if not self.logger.handlers:

            handler = logging.FileHandler(log_file)

            formatter = logging.Formatter(
                "%(asctime)s | %(levelname)s | %(message)s"
            )

            handler.setFormatter(formatter)
            self.logger.addHandler(handler)

    def log_event(self, message):
        self.logger.info(message)

    def log_state_change(self, flow_id, old_state, new_state, current_time):

        self.logger.info(
            "Time %s | Flow %s | State changed: %s -> %s",
            current_time,
            flow_id,
            old_state,
            new_state
        )

    def log_allocation(self, flow_id, allocated, current_time):

        self.logger.info(
            "Time %s | Flow %s | Allocated bandwidth: %s Mbps",
            current_time,
            flow_id,
            allocated
        )

    def log_error(self, message):
        self.logger.error(message)