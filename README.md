# City Traffic Flow Solver 🚦

**Intelligent Traffic Management System | Rule-Based Adaptive Traffic Optimization**

## 1. Overview

City Traffic Flow Solver is a simulation-based intelligent traffic management system designed to model a four-way road intersection and dynamically allocate traffic signal time based on congestion and vehicle waiting time.

Unlike traditional fixed-time traffic signals, the system evaluates traffic demand and selects the signal phase with higher priority. It also incorporates waiting-time fairness and starvation prevention.

The project combines a Python-based traffic simulation engine, mathematical traffic-flow solving functionality using SymPy, and an interactive Streamlit dashboard.

## 2. Problem Statement

Traditional fixed-time traffic signals allocate predetermined green-light durations, even when traffic demand differs significantly between roads.

This can lead to:

- Unnecessary waiting during low-traffic periods.
- Long queues on heavily congested roads.
- Inefficient allocation of green-light time.
- Unfair waiting times between approaches.

**Objective:** Develop a simulation-based traffic management system that adapts signal decisions to changing traffic demand while considering congestion and waiting-time fairness.

## 3. Key Features

- Four-way intersection simulation (North, South, East and West).
- Adaptive traffic signal phase selection.
- Congestion-based priority calculation.
- Waiting-time-based priority calculation.
- Starvation prevention for overdue phases.
- Adaptive green-light duration.
- Yellow and all-red safety transition intervals.
- FIFO vehicle queue management.
- Poisson-based vehicle arrival simulation.
- Vehicle departure and waiting-time tracking.
- Mathematical traffic-flow equation construction.
- Symbolic linear-system solving using SymPy.
- Mathematical and physical solution validation.
- Interactive Streamlit dashboard.
- Automated unit testing.
- Multi-scenario and multi-seed performance experiments.

## 4. How the System Works

The traffic controller operates using two compatible signal phases:

- **North–South:** North and South receive green simultaneously.
- **East–West:** East and West receive green simultaneously.

The controller evaluates traffic information and selects the phase with the higher calculated priority.

### Priority calculation

The controller uses a weighted scoring model:

- Congestion contribution: 60%.
- Waiting-time contribution: 40%.

Within each contribution:

- Average road score: 70%.
- Highest individual road score: 30%.

This helps prevent one highly congested or long-waiting road from being hidden by its paired road's lower demand.

### Starvation prevention

The controller monitors the maximum waiting time in each phase.

When a phase reaches the configured waiting threshold of 120 seconds, it receives priority over a phase that has not reached that threshold.

If both phases are overdue, the phase with the longer wait is selected. Tie-breaking alternates to help maintain fairness.

### Adaptive green duration

Green duration is calculated according to the selected phase's priority and constrained by configurable minimum and maximum limits.

Default configuration:

- Minimum green: 10 seconds.
- Maximum green: 60 seconds.
- Yellow interval: 3 seconds.
- All-red interval: 1 second.

## 5. Mathematical Traffic-Flow Engine

The project also includes a mathematical component for analysing traffic flow through a road network.

### Flow conservation

At each junction, the system constructs equations based on the conservation principle:

**Total incoming flow = Total outgoing flow**

Known road flows and unknown road flows are represented mathematically to construct a system of linear equations.

### Role of SymPy

SymPy is used for symbolic mathematical operations, including:

- Creating symbolic variables.
- Constructing mathematical equations and matrices.
- Calculating matrix rank.
- Solving systems of linear equations.
- Classifying systems as having unique, infinite or no solutions.
- Simplifying mathematical expressions.
- Verifying calculated solutions.

### Solution validation

The validation component checks:

- Whether a calculated solution satisfies the equations.
- Whether traffic-flow values are non-negative.
- Whether calculated flows exceed specified road capacities.

The mathematical engine and adaptive traffic signal controller are separate components with different responsibilities.

## 6. System Architecture

| File | Responsibility |
|---|---|
| `app.py` | Interactive Streamlit dashboard |
| `traffic_signal_controller.py` | Signal selection, priority and green-duration logic |
| `traffic_simulation.py` | Vehicle arrivals, queues, departures and waiting times |
| `network.py` | Traffic network representation and network validation |
| `equation_builder.py` | Mathematical equation construction |
| `solver.py` | Symbolic mathematical solving using SymPy |
| `validator.py` | Mathematical and physical solution validation |
| `main.py` | Main program entry point |

### Testing and experiments

| File | Purpose |
|---|---|
| `test_network.py` | Traffic network structure and input validation tests |
| `test_equation_builder.py` | Traffic-flow equation construction tests |
| `test_solver.py` | Mathematical solver tests |
| `test_validator.py` | Mathematical and traffic-flow validation tests |
| `test_fairness.py` | Traffic fairness tests |
| `test_traffic_signal.py` | Signal controller tests |
| `test_traffic_simulation.py` | Simulation tests |
| `benchmark.py` | Fixed-time versus intelligent-controller comparison |
| `stress_test.py` | Performance under different traffic loads |
| `throughput_experiment.py` | Vehicle throughput measurement |
| `capacity_analysis.py` | Theoretical service capacity analysis |
| `accurate_wait_validation.py` | Waiting-time validation |
| `multi_seed_fairness.py` | Multi-seed fairness analysis |
| `multi_scenario_fairness.py` | Multiple traffic scenario analysis |
| `green_efficiency_experiment.py` | Idle green service opportunity analysis |

## 7. Simulation Methodology

The simulation uses:

- Poisson-based vehicle arrivals.
- FIFO queues for each approach.
- A configurable vehicle service rate.
- Second-by-second simulation time advancement.
- Waiting-time measurement for completed and remaining vehicles.
- Reproducible random seeds for experiments.

The default service rate is one vehicle per second per green approach.

## 8. Experimental Results

The intelligent controller was compared with a fixed-time alternating controller using a one-hour simulation across ten random seeds.

| Metric | Fixed-time controller | Intelligent controller |
|---|---:|---:|
| Average waiting time | 14.28 seconds | 9.93 seconds |
| Average vehicles departed | 2206.7 | 2213.9 |
| Average remaining vehicles | 11.8 | 4.6 |

**Measured average waiting-time improvement: 30.46%.**

The intelligent controller achieved lower average waiting time in all ten tested seeds.

Additional throughput experiments across ten seeds showed:

| Traffic scenario | Completion rate | Average waiting time |
|---|---:|---:|
| Balanced traffic | 99.73% | 10.13 seconds |
| Heavy North traffic | 99.34% | 20.12 seconds |
| Heavy West traffic | 99.37% | 19.99 seconds |
| Heavy traffic on all roads | 99.18% | 27.40 seconds |

These results are based on simulated traffic conditions and do not guarantee equivalent real-world performance.

The fixed-time controller is a baseline comparator; results should be interpreted in the context of the selected baseline and experimental assumptions.

## 9. Installation and Execution

### Requirements

- Python 3.
- pip.
- Streamlit.
- SymPy.

### Get the project

Download or clone the project repository and open the project directory in Terminal.

### Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the dashboard

```bash
streamlit run app.py
```

Open the local URL displayed in Terminal, normally:

```text
http://localhost:8501
```

### Run automated tests

```bash
python3 -m unittest discover -v
```

## 10. Testing

The project currently passes **83 automated unit tests**, with zero failures in the latest full test run.

Testing covers:

- Traffic network structure and input validation.
- Traffic-flow equation construction.
- Mathematical solver behaviour.
- Input and solution validation.
- Traffic priority calculations.
- Signal phase selection.
- Starvation prevention.
- Green-duration limits.
- Vehicle arrivals and departures.
- FIFO queue behaviour.
- Waiting-time recording.
- Simulation time progression.

## 11. Limitations and Future Scope

This project is an educational traffic simulation, not a certified real-world traffic signal controller.

### Current limitations

- The intersection uses two combined signal phases.
- Paired approaches receive green simultaneously.
- Vehicle arrivals are simulated rather than obtained from live sensors.
- The model does not fully represent turning conflicts, pedestrians, emergency vehicles or real road geometry.
- The simplified service rate does not represent all real-world driving conditions.
- The dashboard animation is a visual preview and is not a synchronized physical traffic simulation.

### Potential future improvements

- Real-time traffic camera and sensor integration.
- Individual approach demand estimation.
- Emergency vehicle prioritization.
- Pedestrian crossing management.
- Multi-intersection coordination.
- Machine-learning-based traffic prediction.
- Testing with real traffic datasets.

## 12. Project Disclaimer

This project is developed for educational, experimental and demonstration purposes.

Its simulated signal decisions should not be used to control real-world traffic infrastructure.

---

**Project:** City Traffic Flow Solver  
**Team:** Digital Dynamos  
**Category:** Intelligent Transportation / Traffic Optimization  
**Technology:** Python, Streamlit, SymPy  
**Approach:** Rule-Based Adaptive Traffic Signal Control