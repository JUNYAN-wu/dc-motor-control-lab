"""Armature-controlled DC motor and voltage-limited PI controller (SI units)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Motor:
    resistance: float = 1.2
    inductance: float = 0.02
    torque_constant: float = 0.08
    back_emf: float = 0.08
    inertia: float = 0.002
    friction: float = 0.001


@dataclass(frozen=True)
class Controller:
    kp: float = 0.8
    ki: float = 8.0
    voltage_limit: float = 24.0
    anti_windup: bool = True


def simulate(motor=Motor(), controller=Controller(), target=100.0,
             duration=3.0, dt=0.0005, load=0.0, load_time=1.5):
    """Forward Euler integration. Load torque is applied from load_time onward."""
    if dt <= 0 or duration <= 0 or motor.inductance <= 0 or motor.inertia <= 0:
        raise ValueError("Time and motor storage parameters must be positive")
    if controller.voltage_limit <= 0:
        raise ValueError("Voltage limit must be positive")
    current = speed = integral = 0.0
    rows = []
    for k in range(round(duration / dt) + 1):
        t = k * dt
        torque = load if t >= load_time else 0.0
        error = target - speed
        raw = controller.kp * error + controller.ki * integral
        voltage = max(-controller.voltage_limit, min(controller.voltage_limit, raw))
        rows.append((t, target, speed, current, voltage, torque))
        # Conditional integration prevents accumulation into saturation.
        if (not controller.anti_windup or raw == voltage
                or (raw > voltage and error < 0)
                or (raw < voltage and error > 0)):
            integral += error * dt
        di = (voltage - motor.resistance * current - motor.back_emf * speed) / motor.inductance
        dw = (motor.torque_constant * current - motor.friction * speed - torque) / motor.inertia
        current += di * dt
        speed += dw * dt
    return rows


def metrics(rows):
    """Step metrics for positive targets. Settling requires staying in the 2% band."""
    target = rows[0][1]
    if target <= 0:
        raise ValueError("Metrics require a positive target")
    speeds = [r[2] for r in rows]
    rise = next((r[0] for r in rows if r[2] >= 0.9 * target), None)
    outside = [i for i, s in enumerate(speeds) if abs(s - target) > 0.02 * target]
    settle = (rows[outside[-1] + 1][0] if outside and outside[-1] + 1 < len(rows)
              else (0.0 if not outside else None))
    return {"time_to_90_s": rise, "settling_2pct_s": settle,
            "overshoot_pct": max(0.0, (max(speeds) / target - 1) * 100),
            "final_error_rad_s": target - speeds[-1]}
