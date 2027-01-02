"""
Convert an iperf3 JSON result into this simulator's workload CSV.

Suggested controlled loopback experiment:
  Terminal 1: iperf3 -s
  Terminal 2: iperf3 -c 127.0.0.1 -u -b 12M -P 3 -t 10 -J > iperf_result.json
  Then: python3 experiments/real_workload.py iperf_result.json data/real_workload.csv

Each iperf3 parallel stream becomes one simulated flow. Its measured average
throughput is used as the demand estimate. This is an observed-workload input,
not proof that the simulator reproduces the real kernel's packet scheduler.
"""
import argparse
import csv
import json
import math


def convert_iperf_json(input_path, output_path):
    with open(input_path, "r", encoding="utf-8") as file:
        report = json.load(file)

    end = report.get("end", {})
    streams = end.get("streams", [])
    if not streams:
        raise ValueError("No stream results found. Check that iperf3 completed successfully.")

    rows = []
    for index, stream_info in enumerate(streams, start=1):
        stream = stream_info.get("sender") or stream_info.get("receiver") or {}
        bits_per_second = stream.get("bits_per_second")
        seconds = stream.get("seconds", end.get("sum", {}).get("seconds", 1))
        if bits_per_second is None or not math.isfinite(float(bits_per_second)):
            continue
        demand_mbps = max(0.01, float(bits_per_second) / 1_000_000)
        duration = max(1, int(round(float(seconds))))
        rows.append({
            "flow_id": "IPERF%02d" % index,
            "application": "iperf3 UDP stream",
            "demand": round(demand_mbps, 3),
            "priority": 2,
            "weight": 1,
            "arrival_time": 0,
            "duration": duration,
        })

    if not rows:
        raise ValueError("iperf3 JSON did not contain usable stream throughput values.")

    with open(output_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=[
            "flow_id", "application", "demand", "priority",
            "weight", "arrival_time", "duration"
        ])
        writer.writeheader()
        writer.writerows(rows)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert iperf3 JSON to simulator CSV.")
    parser.add_argument("input_json", help="iperf3 JSON output file")
    parser.add_argument("output_csv", help="CSV workload destination")
    args = parser.parse_args()
    converted = convert_iperf_json(args.input_json, args.output_csv)
    print("Created %s with %d flows." % (args.output_csv, len(converted)))
    for row in converted:
        print(row)
