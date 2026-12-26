"""Deterministic tuning and numerical verification experiments."""
from .model import Controller, simulate, metrics


def score(rows):
    """Dimensionless tracking cost plus voltage effort and peak overshoot."""
    target = rows[0][1]
    dt = rows[1][0] - rows[0][0]
    limit = max(abs(r[4]) for r in rows) or 1.0
    iae = sum(abs(r[1] - r[2]) / target for r in rows) * dt
    effort = sum((r[4] / limit)**2 for r in rows) * dt
    return iae + 0.002 * effort + 0.2 * metrics(rows)["overshoot_pct"] / 100


def tune():
    """Grid search on a fixed load-step scenario, including the default gains."""
    candidates = []
    for kp in (0.2, 0.4, 0.6, 0.8, 1.2, 1.6):
        for ki in (2.0, 4.0, 8.0, 12.0, 16.0):
            controller = Controller(kp=kp, ki=ki)
            rows = simulate(controller=controller, load=0.3, dt=0.001)
            candidates.append((score(rows), kp, ki))
    best, kp, ki = min(candidates)
    baseline = score(simulate(load=0.3, dt=0.001))
    return {"kp": kp, "ki": ki, "score": best, "baseline_score": baseline,
            "candidates": len(candidates)}


def convergence():
    """Compare sampled Euler responses to a fine-step RK4 reference."""
    reference = simulate(load=0.3, dt=0.000125, method="rk4")
    result = []
    for dt in (0.002, 0.001, 0.0005, 0.00025):
        rows = simulate(load=0.3, dt=dt)
        stride = round(dt / 0.000125)
        errors = [abs(r[2] - reference[i * stride][2]) for i, r in enumerate(rows)]
        result.append({"dt_s": dt, "max_speed_difference_rad_s": max(errors),
                       "final_speed_difference_rad_s": errors[-1]})
    return result
