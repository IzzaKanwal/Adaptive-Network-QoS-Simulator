import csv

from simulator.models import NetworkFlow


class InputHandler:

    REQUIRED_COLUMNS = [
        "flow_id",
        "application",
        "demand",
        "priority",
        "weight",
        "arrival_time",
        "duration"
    ]

    def load_from_csv(self, file_path):

        flows = []

        try:
            with open(file_path, "r", newline="") as file:

                reader = csv.DictReader(file)

                # Check CSV columns
                if reader.fieldnames is None:
                    raise ValueError("CSV file is empty.")

                missing_columns = [
                    column for column in self.REQUIRED_COLUMNS
                    if column not in reader.fieldnames
                ]

                if missing_columns:
                    raise ValueError(
                        f"Missing CSV columns: {missing_columns}"
                    )

                # Read each row
                for row_number, row in enumerate(reader, start=2):

                    try:
                        flow_id = row["flow_id"].strip()
                        application = row["application"].strip()

                        demand = float(row["demand"])
                        priority = int(row["priority"])
                        weight = float(row["weight"])
                        arrival_time = int(row["arrival_time"])
                        duration = int(row["duration"])

                        # Validate values
                        if not flow_id:
                            raise ValueError("Flow ID cannot be empty.")

                        if not application:
                            raise ValueError("Application cannot be empty.")

                        if demand <= 0:
                            raise ValueError("Demand must be positive.")

                        if priority not in [1, 2, 3]:
                            raise ValueError(
                                "Priority must be 1, 2, or 3."
                            )

                        if weight <= 0:
                            raise ValueError("Weight must be positive.")

                        if arrival_time < 0:
                            raise ValueError(
                                "Arrival time cannot be negative."
                            )

                        if duration <= 0:
                            raise ValueError(
                                "Duration must be positive."
                            )

                        flow = NetworkFlow(
                            flow_id=flow_id,
                            application=application,
                            demand=demand,
                            priority=priority,
                            weight=weight,
                            arrival_time=arrival_time,
                            duration=duration
                        )

                        flows.append(flow)

                    except (ValueError, TypeError, AttributeError) as error:
                        raise ValueError(
                            f"Invalid data at CSV row {row_number}: {error}"
                        ) from error

        except FileNotFoundError:
            raise FileNotFoundError(
                f"CSV file not found: {file_path}"
            )

        if not flows:
            raise ValueError("CSV file contains no valid network flows.")

        return flows