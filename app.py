
import streamlit as st

from traffic_simulation import TrafficSimulation
from traffic_signal_controller import TrafficSignalController


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="City Traffic Flow Solver",
    page_icon="🚦",
    layout="wide"
)


# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown("""
<style>
.stApp {
    background-color: #10151c;
    color: #f1f5f9;
}

h1, h2, h3 {
    color: #f8fafc;
}

.main-title {
    font-size: 34px;
    font-weight: 800;
    letter-spacing: 1px;
}

.subtitle {
    color: #94a3b8;
    font-size: 15px;
    margin-bottom: 25px;
}

.stButton button {
    border-radius: 9px;
    font-weight: bold;
    min-height: 42px;
}

div[data-testid="stMetric"] {
    background: #19232e;
    border: 1px solid #334155;
    padding: 14px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# INITIALIZE SIMULATION
# =====================================================

if "simulation" not in st.session_state:
    st.session_state.simulation = TrafficSimulation()

if "controller" not in st.session_state:
    st.session_state.controller = TrafficSignalController()

if "last_decision" not in st.session_state:
    st.session_state.last_decision = None


simulation = st.session_state.simulation
controller = st.session_state.controller


# =====================================================
# HEADER
# =====================================================

st.markdown(
    '<div class="main-title">🚦 CITY TRAFFIC FLOW SOLVER</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Intelligent Traffic Management System | '
    'Rule-Based Traffic Optimisation'
    '</div>',
    unsafe_allow_html=True
)


# =====================================================
# SIDEBAR CONTROLS
# =====================================================

st.sidebar.title("⚙️ Simulation Controls")

st.sidebar.write(
    "Control and monitor the four-way intersection."
)

if st.sidebar.button(
    "▶ Run One Signal Cycle",
    width="stretch"
):
    decision = simulation.run_cycle(controller)
    st.session_state.last_decision = decision


if st.sidebar.button(
    "↻ Reset Simulation",
    width="stretch"
):
    st.session_state.simulation = TrafficSimulation()
    st.session_state.controller = TrafficSignalController()
    st.session_state.last_decision = None
    st.rerun()


st.sidebar.divider()

st.sidebar.metric(
    "Simulation Time",
    f"{simulation.time} seconds"
)

st.sidebar.caption(
    "Each cycle includes green, yellow and all-red intervals."
)


# =====================================================
# LIVE TRAFFIC STATISTICS
# =====================================================

st.header("📊 Live Traffic Statistics")

directions = ["N", "S", "E", "W"]

columns = st.columns(4)

for column, direction in zip(columns, directions):
    road = simulation.roads[direction]

    with column:
        st.metric(
            label=f"{direction} Direction",
            value=len(road["queue"]),
            delta=f"{road['total_departed']} departed"
        )


# =====================================================
# SIGNAL CONTROLLER INFORMATION
# =====================================================

st.header("🧠 Intelligent Signal Controller")

decision = st.session_state.last_decision

if decision:
    phase = decision["phase"]

    st.success(
        f"Last selected phase: {phase.replace('_', ' ')}"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Priority Score",
        round(decision["priority"], 3)
    )

    col2.metric(
        "Green Duration",
        f"{decision['green_duration']} sec"
    )

    col3.metric(
        "Simulation Time",
        f"{simulation.time} sec"
    )

    st.caption(
        "The intersection displays a preview of the selected "
        "green phase. Remaining vehicles are shown separately."
    )

else:
    st.info(
        "No signal decision yet. Run one signal cycle to begin."
    )


# =====================================================
# SIGNAL STATE
# =====================================================

ns_green = (
    decision is not None
    and decision["phase"] == "NORTH_SOUTH"
)

ew_green = (
    decision is not None
    and decision["phase"] == "EAST_WEST"
)


def make_signal(is_green):
    if is_green:
        return """
        <span class="signal green"></span>
        <span class="signal-label green-text">GREEN</span>
        """

    return """
    <span class="signal red"></span>
    <span class="signal-label red-text">RED</span>
    """


# =====================================================
# VEHICLE DISPLAY
# =====================================================

def make_vehicles(direction, is_green):

    count = len(simulation.roads[direction]["queue"])

    if count == 0:
        return """
        <div class="empty">
            Queue cleared
        </div>
        """

    visible_count = min(count, 8)

    movement_class = "moving" if is_green else "stopped"

    vehicles = ""

    for index in range(visible_count):
        vehicles += (
            f'<span class="car {movement_class}" '
            f'style="--delay:{index * 0.18}s;">🚗</span>'
        )

    if count > visible_count:
        vehicles += (
            f'<span class="extra">+{count - visible_count} more</span>'
        )

    return f'<div class="cars {direction.lower()}">{vehicles}</div>'


# =====================================================
# INTERSECTION DATA
# =====================================================

north_count = len(simulation.roads["N"]["queue"])
south_count = len(simulation.roads["S"]["queue"])
east_count = len(simulation.roads["E"]["queue"])
west_count = len(simulation.roads["W"]["queue"])

north_signal = make_signal(ns_green)
south_signal = make_signal(ns_green)
east_signal = make_signal(ew_green)
west_signal = make_signal(ew_green)

north_cars = make_vehicles("N", ns_green)
south_cars = make_vehicles("S", ns_green)
east_cars = make_vehicles("E", ew_green)
west_cars = make_vehicles("W", ew_green)


# =====================================================
# INTERSECTION HTML AND ANIMATION
# =====================================================

intersection_html = f"""
<style>

* {{
    box-sizing: border-box;
}}

.traffic-container {{
    width: 100%;
    background: #10151c;
    color: white;
    font-family: Arial, sans-serif;
    padding: 5px;
}}

.intersection {{
    display: grid;
    grid-template-columns: 1fr 1.5fr 1fr;
    grid-template-rows: 155px 185px 155px;
    width: 100%;
    max-width: 1050px;
    margin: auto;
}}

.road {{
    background-color: #343b44;
    display: flex;
    justify-content: center;
    align-items: center;
    flex-direction: column;
    gap: 12px;
    padding: 8px;
    text-align: center;
    overflow: hidden;
    border: 1px solid #526071;
    transition: background-color 0.3s ease;
}}

.road.green-road {{
    background-color: #194235;
    border: 2px solid #00e676;
    box-shadow: inset 0 0 16px rgba(0, 230, 118, 0.16);
}}

.road.red-road {{
    background-color: #343b44;
}}

.vertical {{
    background-image: linear-gradient(
        to right,
        transparent 49.5%,
        #f4d35e 49.5%,
        #f4d35e 50.5%,
        transparent 50.5%
    );
}}

.horizontal {{
    background-image: linear-gradient(
        to bottom,
        transparent 49.5%,
        #f4d35e 49.5%,
        #f4d35e 50.5%,
        transparent 50.5%
    );
}}

.north {{
    grid-column: 2;
    grid-row: 1;
}}

.west {{
    grid-column: 1;
    grid-row: 2;
}}

.center {{
    grid-column: 2;
    grid-row: 2;
    background: #222a33;
    border: 3px solid #64748b;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
    gap: 10px;
    padding: 8px;
}}

.east {{
    grid-column: 3;
    grid-row: 2;
}}

.south {{
    grid-column: 2;
    grid-row: 3;
}}

.direction {{
    font-size: 15px;
    font-weight: bold;
    letter-spacing: 1px;
}}

.signal {{
    width: 13px;
    height: 13px;
    display: inline-block;
    border-radius: 50%;
    border: 1px solid white;
    vertical-align: middle;
}}

.signal.green {{
    background: #00e676;
    box-shadow: 0 0 14px #00e676;
}}

.signal.red {{
    background: #ff3030;
    box-shadow: 0 0 12px #ff3030;
}}

.signal-label {{
    font-size: 10px;
}}

.green-text {{
    color: #00e676;
}}

.red-text {{
    color: #ff5555;
}}

.cars {{
    display: flex;
    align-items: center;
    justify-content: center;
    flex-wrap: wrap;
    gap: 4px;
    min-height: 30px;
    max-width: 100%;
}}

.car {{
    font-size: 21px;
    display: inline-block;
}}

.car.stopped {{
    animation: none;
}}

.car.moving {{
    animation-duration: 1.5s;
    animation-timing-function: ease-in-out;
    animation-iteration-count: infinite;
    animation-delay: var(--delay);
}}

.north .car.moving {{
    animation-name: moveNorth;
}}

.south .car.moving {{
    animation-name: moveSouth;
}}

.west .car.moving {{
    animation-name: moveWest;
}}

.east .car.moving {{
    animation-name: moveEast;
}}

@keyframes moveNorth {{
    0%, 100% {{ transform: translateY(-5px); }}
    50% {{ transform: translateY(12px); }}
}}

@keyframes moveSouth {{
    0%, 100% {{ transform: translateY(5px); }}
    50% {{ transform: translateY(-12px); }}
}}

@keyframes moveWest {{
    0%, 100% {{ transform: translateX(-5px); }}
    50% {{ transform: translateX(12px); }}
}}

@keyframes moveEast {{
    0%, 100% {{ transform: translateX(5px); }}
    50% {{ transform: translateX(-12px); }}
}}

.empty {{
    font-size: 12px;
    color: #cbd5e1;
}}

.extra {{
    color: #facc15;
    font-size: 11px;
}}

.count {{
    font-size: 12px;
    color: #e2e8f0;
    font-weight: bold;
}}

.center h2 {{
    font-size: 23px;
    margin: 0;
}}

.center p {{
    font-size: 12px;
    color: #cbd5e1;
    margin: 0;
}}

@media(max-width: 600px) {{
    .intersection {{
        grid-template-columns: 1fr 1.2fr 1fr;
        grid-template-rows: 125px 155px 125px;
    }}

    .car {{
        font-size: 14px;
    }}

    .direction {{
        font-size: 11px;
    }}

    .center h2 {{
        font-size: 15px;
    }}
}}

</style>

<div class="traffic-container">
<div class="intersection">

    <div class="road vertical north {"green-road" if ns_green else "red-road"}">
        <div class="direction">
            NORTH {north_signal}
        </div>
        {north_cars}
        <div class="count">
            {north_count} VEHICLES REMAINING
        </div>
    </div>

    <div class="road horizontal west {"green-road" if ew_green else "red-road"}">
        <div class="direction">
            WEST {west_signal}
        </div>
        {west_cars}
        <div class="count">
            {west_count} VEHICLES REMAINING
        </div>
    </div>

    <div class="center">
        <h2>🚦 JUNCTION</h2>
        <p>INTELLIGENT TRAFFIC CONTROL</p>
        <p>Simulation: {simulation.time} seconds</p>
        <p>
            {"NORTH-SOUTH" if ns_green else
             "EAST-WEST" if ew_green else "WAITING"}
        </p>
    </div>

    <div class="road horizontal east {"green-road" if ew_green else "red-road"}">
        <div class="direction">
            EAST {east_signal}
        </div>
        {east_cars}
        <div class="count">
            {east_count} VEHICLES REMAINING
        </div>
    </div>

    <div class="road vertical south {"green-road" if ns_green else "red-road"}">
        <div class="direction">
            SOUTH {south_signal}
        </div>
        {south_cars}
        <div class="count">
            {south_count} VEHICLES REMAINING
        </div>
    </div>

</div>
</div>
"""


# =====================================================
# DISPLAY INTERSECTION
# =====================================================

st.header("🛣️ Four-Way Intersection")

st.html(intersection_html)

st.caption(
    "GREEN = permitted movement | RED = stopped. "
    "Vehicles remaining are the actual queues after the completed "
    "simulation cycle. Animation is a visual preview."
)


# =====================================================
# TRAFFIC ANALYSIS TABLE
# =====================================================

st.header("📋 Traffic Analysis")

table_data = []

for direction, road in simulation.roads.items():

    table_data.append({
        "Direction": direction,
        "Signal": (
            "GREEN" if
            (direction in ("N", "S") and ns_green)
            or
            (direction in ("E", "W") and ew_green)
            else "RED"
        ),
        "Vehicles Remaining": len(road["queue"]),
        "Total Arrived": road["total_arrived"],
        "Total Departed": road["total_departed"],
        "Arrival Rate (vehicles/min)": road["arrival_rate"]
    })


st.dataframe(
    table_data,
    width="stretch",
    hide_index=True
)


# =====================================================
# SIMULATION SUMMARY
# =====================================================

st.header("📈 Simulation Summary")

total_arrived = sum(
    road["total_arrived"]
    for road in simulation.roads.values()
)

total_departed = sum(
    road["total_departed"]
    for road in simulation.roads.values()
)

total_waiting = sum(
    len(road["queue"])
    for road in simulation.roads.values()
)

a, b, c = st.columns(3)

a.metric("Total Arrived", total_arrived)
b.metric("Total Departed", total_departed)
c.metric("Vehicles Remaining", total_waiting)

st.write(
    f"**Simulation time:** {simulation.time} seconds"
)


# =====================================================
# PROJECT DISCLAIMER
# =====================================================

st.divider()

st.caption(
    "Educational traffic simulation only. "
    "This dashboard is not certified for real-world traffic control."
)
