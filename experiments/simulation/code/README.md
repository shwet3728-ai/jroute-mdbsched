# Step 1 - Math/Formula Simulation (Laptop-Friendly)

Purpose: validate formula structure and decision logic before real hardware experiments.

## Runs
- `run_math_simulation.py` - v1 PnC grid (J-ROUTE + MDB-Sched proxy)
- `run_math_simulation_v2.py` - J-ROUTE v2 (clearer cascade semantics, broader regime)
- `run_mdbsched_sensitivity.py` - MDB-Sched sensitivity v1
- `run_mdbsched_sensitivity_v2.py` - MDB-Sched sensitivity v2

## Outputs
Saved in `../../experiments/simulation/results/` as CSV + JSON summaries.

## Note
This is mathematical/proxy validation only. No NVIDIA GPU energy counters or HBM byte counters were used.
