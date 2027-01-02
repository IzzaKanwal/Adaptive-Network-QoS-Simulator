"""Streamlit dashboard. Run from the repository root: streamlit run dashboard/app.py"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import streamlit as st
import pandas as pd

from simulator.engine import SimulationEngine
from simulator.input_handler import InputHandler
from simulator.workload_generator import WorkloadGenerator
from simulator.policies import equal_share, priority_based, weighted_fair_sharing
from simulator.metrics import calculate_metrics

st.set_page_config(page_title="Adaptive Network QoS Simulator",
                   page_icon="📶", layout="wide")
st.title("Adaptive Network Bandwidth Allocation & QoS Simulator")
st.caption("Compare allocation policies using the same workload and link capacity.")

POLICIES = {
    "Equal Share": equal_share,
    "Priority-Based": priority_based,
    "Weighted Fair Sharing": weighted_fair_sharing,
}

with st.sidebar:
    st.header("Simulation settings")
    capacity = st.number_input("Link capacity (Mbps)", min_value=0.1,
                               value=20.0, step=1.0)
    source = st.radio("Workload source", ["Sample CSV", "Upload CSV", "Seeded random"])
    uploaded = None
    if source == "Upload CSV":
        uploaded = st.file_uploader("Choose workload CSV", type=["csv"])
    seed = st.number_input("Random seed", min_value=0, value=42, step=1)
    count = st.number_input("Number of random flows", min_value=1,
                            max_value=100, value=8, step=1)
    run_button = st.button("Run comparison", type="primary", use_container_width=True)

def load_workload():
    if source == "Sample CSV":
        return InputHandler().load_from_csv(os.path.join(ROOT, "data", "sample_workload.csv"))
    if source == "Upload CSV":
        if uploaded is None:
            raise ValueError("Upload a CSV file first.")
        import tempfile
        with tempfile.NamedTemporaryFile(mode="wb", suffix=".csv", delete=False) as tmp:
            tmp.write(uploaded.getvalue())
            temp_path = tmp.name
        try:
            return InputHandler().load_from_csv(temp_path)
        finally:
            os.unlink(temp_path)
    return WorkloadGenerator(seed=int(seed)).generate_random_workload(int(count))

if run_button:
    try:
        flows = load_workload()
        st.session_state["workload"] = flows
        st.session_state["capacity"] = float(capacity)
        st.session_state["results"] = {}
        for name, policy in POLICIES.items():
            # A fresh set of flow objects is required because the engine updates state.
            from copy import deepcopy
            engine = SimulationEngine(float(capacity), deepcopy(flows))
            raw = engine.run(policy)
            metrics = calculate_metrics(raw, float(capacity))
            st.session_state["results"][name] = {"raw": raw, "metrics": metrics}
        st.session_state["source_name"] = source
    except Exception as exc:
        st.error(str(exc))

if "results" not in st.session_state:
    st.info("Choose a workload and click **Run comparison** to begin.")
    st.markdown("CSV columns: `flow_id, application, demand, priority, weight, arrival_time, duration`.")
    st.stop()

results = st.session_state["results"]
capacity_used = st.session_state["capacity"]
st.subheader("Policy comparison")
summary_rows = []
for name, result in results.items():
    s = result["metrics"]["summary"]
    summary_rows.append({
        "Policy": name,
        "Average throughput (Mbps)": round(s["average_throughput_mbps"], 3),
        "Utilization (%)": round(s["average_utilization_percent"], 2),
        "Demand satisfaction (%)": round(s["overall_demand_satisfaction_percent"], 2),
        "Jain fairness": round(s["average_jain_fairness"], 4),
        "Unmet demand (Mbps·s)": round(s["total_unmet_demand_mbps_seconds"], 3),
        "Data delivered (Mbit)": round(s["total_data_delivered_mbit"], 3),
    })
st.dataframe(pd.DataFrame(summary_rows), use_container_width=True, hide_index=True)

st.subheader("Key metrics")
cols = st.columns(3)
best_throughput = max(results, key=lambda n: results[n]["metrics"]["summary"]["average_throughput_mbps"])
best_fairness = max(results, key=lambda n: results[n]["metrics"]["summary"]["average_jain_fairness"])
best_util = max(results, key=lambda n: results[n]["metrics"]["summary"]["average_utilization_percent"])
cols[0].metric("Highest throughput", best_throughput,
               f'{results[best_throughput]["metrics"]["summary"]["average_throughput_mbps"]:.2f} Mbps')
cols[1].metric("Highest fairness", best_fairness,
               f'{results[best_fairness]["metrics"]["summary"]["average_jain_fairness"]:.3f}')
cols[2].metric("Highest utilization", best_util,
               f'{results[best_util]["metrics"]["summary"]["average_utilization_percent"]:.1f}%')

st.subheader("Allocation per flow")
policy_choice = st.selectbox("Select policy for detailed charts", list(POLICIES))
chosen = results[policy_choice]["metrics"]
flow_df = pd.DataFrame(chosen["flows"])
if not flow_df.empty:
    st.bar_chart(flow_df.set_index("flow_id")[["average_allocated_mbps"]])
    st.dataframe(flow_df, use_container_width=True, hide_index=True)

st.subheader("Simulation timeline")
timeline_df = pd.DataFrame(chosen["timeline"])
if not timeline_df.empty:
    left, right = st.columns(2)
    left.line_chart(timeline_df.set_index("time")[["allocated_mbps"]])
    right.line_chart(timeline_df.set_index("time")[["utilization_percent"]])
    st.line_chart(timeline_df.set_index("time")[["unmet_demand_mbps"]])
    fairness_df = timeline_df.dropna(subset=["jain_fairness"])
    if not fairness_df.empty:
        st.line_chart(fairness_df.set_index("time")[["jain_fairness"]])

st.caption(
    "Definitions: throughput is average allocated Mbps over simulated one-second "
    "intervals; delivered data is the sum of allocated Mbps × 1 second (Mbit); "
    "utilization is allocated bandwidth divided by link capacity; fairness is "
    "Jain's index over active flows' normalized demand satisfaction at each second. "
    "The displayed fairness value is the mean of seconds containing active flows."
)
