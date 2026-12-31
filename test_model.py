from simulator.models import NetworkFlow

flow1 = NetworkFlow(
    flow_id="F01",
    application="Video Call",
    demand=8,
    priority=3,
    weight=5,
    arrival_time=3,
    duration=5
)

for time in range(10):
    state = flow1.update_state(time)

    print(
        "Time:", time,
        "| Flow:", flow1.flow_id,
        "| State:", state.value
    )