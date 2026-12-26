"""Run reproducible tuning and integration checks."""
import json
from pathlib import Path
from .experiments import convergence, tune
from .model import Controller, simulate, metrics


def main():
    output = Path("results")
    output.mkdir(exist_ok=True)
    search = tune()
    report = {
        "integration_reference": "RK4, dt=0.000125 s, sampled PI",
        "convergence": convergence(),
        "tuning": search,
        "default_metrics": metrics(simulate(load=0.3, dt=0.001)),
        "tuned_metrics": metrics(simulate(load=0.3, dt=0.001,
            controller=Controller(kp=search["kp"], ki=search["ki"]))),
    }
    (output / "validation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
