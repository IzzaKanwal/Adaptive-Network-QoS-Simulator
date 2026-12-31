from simulator.input_handler import InputHandler

handler = InputHandler()

try:
    flows = handler.load_from_csv("data/invalid_workload.csv")

    print("CSV loaded successfully.")

except (ValueError, FileNotFoundError) as error:
    print("Invalid input handled successfully.")
    print("Error:", error)