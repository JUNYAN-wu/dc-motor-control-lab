import argparse
import csv
import json
from pathlib import Path
from .model import Controller, simulate, metrics


def plot(path, cases):
    width, height = 900, 440
    left, top, right, bottom = 70, 42, 865, 370
    xmax = max(rows[-1][0] for _, rows in cases)
    ymax = max(max(r[2] for r in rows) for _, rows in cases) * 1.12
    colors = ["#2563eb", "#dc2626", "#059669"]
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="white"/>',
             '<g font-family="Arial,sans-serif" font-size="13" fill="#334155">',
             '<text x="70" y="25" font-size="19">DC motor speed response</text>']
    for i in range(6):
        x = left + (right-left)*i/5
        y = bottom - (bottom-top)*i/5
        parts += [f'<path d="M{x} {top} V{bottom} M{left} {y} H{right}" stroke="#e2e8f0" fill="none"/>',
                  f'<text x="{x}" y="390" text-anchor="middle">{xmax*i/5:.1f}</text>',
                  f'<text x="60" y="{y+4}" text-anchor="end">{ymax*i/5:.0f}</text>']
    parts += ['<text x="450" y="414">Time (s)</text>', '<text x="8" y="38">rad/s</text>']
    for j, (name, rows) in enumerate(cases):
        points = ' '.join(f'{left+(right-left)*r[0]/xmax:.2f},{bottom-(bottom-top)*r[2]/ymax:.2f}' for r in rows[::10] + [rows[-1]])
        parts += [f'<polyline points="{points}" fill="none" stroke="{colors[j]}" stroke-width="2"/>',
                  f'<text x="{75+j*250}" y="435" fill="{colors[j]}">{name}</text>']
    path.write_text(''.join(parts) + '</g></svg>', encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description="Run DC motor PI experiments")
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    cases = [
        ("No load", simulate()),
        ("Load step 0.3 Nm", simulate(load=0.3)),
        ("Load step, no anti-windup", simulate(controller=Controller(anti_windup=False), load=0.3)),
    ]
    summary = {}
    for i, (name, rows) in enumerate(cases):
        with (args.output / f"case_{i+1}.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["time_s", "target_rad_s", "speed_rad_s", "current_A", "voltage_V", "load_Nm"])
            writer.writerows(rows)
        summary[name] = metrics(rows)
    (args.output / "metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    plot(args.output / "speed.svg", cases)
    print(json.dumps(summary, indent=2))
    print(f"Results saved to {args.output.resolve()}")


if __name__ == "__main__":
    main()
