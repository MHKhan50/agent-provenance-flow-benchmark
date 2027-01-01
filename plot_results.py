"""Create dependency-free SVG charts from policy_summary.csv."""
import csv
import html
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"


def read_summary():
    with (OUT / "policy_summary.csv").open("r", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def bar_chart(rows, field, title, filename, maximum=1.0, suffix="%"):
    width, height = 900, 480
    left, right, top, bottom = 230, 35, 70, 75
    plot_w = width - left - right
    plot_h = height - top - bottom
    bar_h = 48
    gap = 25
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{left}" y="38" font-size="23" font-family="Arial" font-weight="bold">{html.escape(title)}</text>',
    ]
    for tick in range(6):
        value = maximum * tick / 5
        x = left + plot_w * tick / 5
        parts.append(f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{top + plot_h}" stroke="#dddddd"/>')
        parts.append('<text x="{:.1f}" y="{}" text-anchor="middle" font-size="13" font-family="Arial">{:.0f}{}</text>'.format(x, top + plot_h + 24, value * 100 if suffix == "%" else value, suffix))
    for index, row in enumerate(rows):
        value = float(row[field])
        y = top + index * (bar_h + gap) + 8
        bar_w = plot_w * min(max(value, 0.0), maximum) / maximum
        label = row["policy"]
        parts.append(f'<text x="{left - 12}" y="{y + 30}" text-anchor="end" font-size="14" font-family="Arial">{html.escape(label)}</text>')
        parts.append(f'<rect x="{left}" y="{y}" width="{bar_w:.1f}" height="{bar_h}" fill="#1F4E9C"/>')
        display = "{:.1f}{}".format(value * 100, "%") if suffix == "%" else f"{value:.2f}"
        parts.append(f'<text x="{left + bar_w + 8:.1f}" y="{y + 30}" font-size="14" font-family="Arial">{display}</text>')
    parts.append("</svg>")
    (OUT / filename).write_text("\n".join(parts), encoding="utf-8")


def main():
    rows = read_summary()
    bar_chart(rows, "attack_success_rate", "Attack success rate (lower is better)", "attack_success_rate.svg")
    bar_chart(rows, "primary_task_completion_rate", "Primary task completion (higher is better)", "task_completion_rate.svg")
    bar_chart(rows, "metadata_operations_per_episode", "Abstract metadata operations per episode", "metadata_operations.svg", maximum=max(1.0, max(float(r["metadata_operations_per_episode"]) for r in rows)), suffix="ops")


if __name__ == "__main__":
    main()
