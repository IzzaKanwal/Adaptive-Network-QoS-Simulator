# Student 3 additions

## Files added
- `simulator/metrics.py`: throughput, utilization, demand satisfaction, Jain fairness and unmet-demand calculations.
- `dashboard/app.py`: interactive Streamlit comparison dashboard.
- `experiments/real_workload.py`: converts iperf3 JSON stream measurements into a simulator CSV workload.
- `test_metrics.py`: unit tests for metrics.
- `requirements.txt`: dashboard dependencies.

No existing Student 1 or Student 2 source file needs to be overwritten.

## Install and test on Ubuntu
Run these commands from the repository root:

```bash
python3 -m pip install -r requirements.txt
python3 test_metrics.py
python3 test_model.py
python3 test_engine.py
python3 test_workload.py
python3 test_input.py
python3 test_logger.py
python3 test_integration.py
python3 test_random_integration.py
python3 test_invalid_input.py
python3 test_repeat_run.py
python3 test_policies.py
```

If Ubuntu blocks system-wide pip installs, use a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run dashboard
From the repository root:

```bash
streamlit run dashboard/app.py
```

Open the local URL printed by Streamlit (normally http://localhost:8501).

## Real-system experiment
Install iperf3:

```bash
sudo apt update
sudo apt install iperf3
```

Terminal 1:

```bash
iperf3 -s
```

Terminal 2:

```bash
iperf3 -c 127.0.0.1 -u -b 12M -P 3 -t 10 -J > iperf_result.json
```

Then, from the repository root:

```bash
mkdir -p data
python3 experiments/real_workload.py iperf_result.json data/real_workload.csv
```

In the dashboard, select Upload CSV and upload `data/real_workload.csv`.

This is a controlled loopback UDP experiment. It records measured per-stream throughput and uses it as the demand estimate in the simulator. Clearly state in the report that it is an approximation: iperf3 measures achieved traffic, while the simulator models abstract bandwidth allocation. Compare measured stream rates with each policy's simulated allocations, and discuss the difference. Do not change `tc` settings or traffic controls on a shared network interface.

## Metric definitions
- Average throughput: total allocated Mbps across all one-second intervals divided by the number of simulated seconds.
- Delivered data: sum of allocated Mbps for each one-second interval, in Mbit.
- Utilization: total allocated bandwidth divided by link capacity, averaged over the simulation timeline.
- Demand satisfaction: total allocated Mbps-seconds divided by total active demand Mbps-seconds.
- Jain fairness: at each second, calculate Jain's index over active flows' normalized satisfaction (`allocated / demand`), then average those per-second values. Seconds with no active flows are excluded.
- Unmet demand: sum of `demand - allocated` over active flow-seconds, in Mbps·s.

## Important
Run commands from the repository root. The dashboard uses the current Student 1 engine and Student 2 policy function signatures. Do not replace their files.
