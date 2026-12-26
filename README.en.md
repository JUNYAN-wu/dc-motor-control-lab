# DC Motor Control Lab

[中文](README.md)

A reproducible DC motor speed-control simulator with a local interactive dashboard. It implements an armature model, voltage-limited PI control, conditional integration, load steps, gain search and numerical convergence checks. All simulation and UI code uses the Python standard library.

## Run

Use Python 3.10 or newer from the repository directory.

```bash
python -m motorlab
python -m motorlab.web
python -m unittest discover -s tests -v
python -m motorlab.validate
```

Open http://127.0.0.1:8765 for the dashboard. Adjust gains and operating conditions, compare speed, current and voltage against the default case, and export sampled CSV data. The search button evaluates a fixed default load scenario.

## Results

![Speed response](results/speed.svg)

With the default gains, disabling anti-windup produces approximately 46.1% overshoot. A 30-candidate grid search reduces the selected cost from approximately 0.0980 to 0.0935 for the specified load scenario. See the [experiment report](docs/experiment-report.md) for the objective and convergence results.

## Model and limitations

The model integrates armature current and angular speed using forward Euler or RK4. The controller is sampled and its voltage is held over each integration step. Parameters are illustrative. Hardware identification, current limiting, sensor noise and driver dynamics are outside the current model.
