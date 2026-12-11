from pathlib import Path
import base64
import hashlib
import io
import json
import html
import re

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "visualizations/static"

HIGH = "#155B50"
LOW = "#E53935"
TEXT = "#163F48"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "text.color": TEXT,
    "axes.labelcolor": TEXT,
    "xtick.color": TEXT,
    "ytick.color": TEXT,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#666666",
    "figure.facecolor": "white",
    "axes.facecolor": "white"
})

def layout(title):
    fig = plt.figure(figsize=(9, 6.1))

    # Equal horizontal margins.
    # Taller actual plotting area.
    ax = fig.add_axes([0.15, 0.23, 0.70, 0.65])

    fig.text(
        0.5, 0.94, title,
        ha="center", va="center",
        fontsize=13, fontweight="bold"
    )

    return fig, ax

def hover_coordinates(fig, ax, x, y):
    px, py = ax.transData.transform((x, y))
    return [
        float(px / fig.bbox.width),
        float(1 - py / fig.bbox.height)
    ]


def export(fig):
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=220)
    plt.close(fig)
    return buffer.getvalue()

# --------------------------------------------------
# Figure 5A — Initial regression
# --------------------------------------------------

d = pd.read_csv(ROOT / "data/integrated/Wayne_County_Merged_Data.csv")

d = d.dropna(subset=[
    "Median_Household_Income",
    "Physical_Inactivity_Percent"
])

assert len(d) == 567, "Unexpected analysis sample."

fig, ax = layout(
    "Park counts and physical inactivity by income group"
)

rng = np.random.default_rng(1)
handles = {}
hover_a = []

# Preserve original notebook's jitter seed and group order.
for group, color in [
    ("Low Income", LOW),
    ("High Income", HIGH)
]:
    sub = d[d.Income_Group == group]

    x = sub.Park_Count.to_numpy()
    y = sub.Physical_Inactivity_Percent.to_numpy()

    handles[group] = ax.scatter(
        x + rng.uniform(-.18, .18, len(sub)),
        y,
        s=14,
        alpha=.45,
        color=color,
        linewidths=0
    )

    slope, intercept = np.polyfit(x, y, 1)
    xs = np.linspace(0, x.max(), 50)

    ax.plot(
        xs, intercept + slope * xs,
        color=color, linewidth=2.2
    )

ax.set_xlabel(
    "Parks in census tract (count; points jittered)"
)
ax.set_ylabel(
    "Adults with no leisure-time\nphysical activity (%)"
)

fig.legend(
    [handles["High Income"], handles["Low Income"]],
    ["High income", "Low income"],
    loc="center",
    bbox_to_anchor=(0.5, 0.10),
    ncol=2,
    frameon=False
)

fig.canvas.draw()

# Use actual scatter offsets, including the original jitter.
for group in ["Low Income", "High Income"]:
    sub = d[d.Income_Group == group]
    offsets = handles[group].get_offsets()

    assert len(sub) == len(offsets)

    for (_, row), (x, y) in zip(sub.iterrows(), offsets):
        geoid = str(int(row["GEOID"])).zfill(11)

        label = (
            f"Census tract: {geoid}\n"
            f"{group}\n"
            f"Recorded parks: {int(row['Park_Count'])}\n"
            f"Physical inactivity: "
            f"{row['Physical_Inactivity_Percent']:.2f}%"
        )

        hover_a.append(
            hover_coordinates(fig, ax, x, y) + [label]
        )

assert len(hover_a) == 567

png_a = export(fig)

# --------------------------------------------------
# Figure 5B — Regression comparison
# Published model estimates and uncertainty intervals.
# --------------------------------------------------

fig, ax = layout(
    "Park availability across regression models"
)

models = [
    "OLS",
    "Spatial error",
    "Spatial lag\n(total impact)"
]

high = np.array([
    [-0.3383773516354267, -0.6193189985222894, -0.057435704748563965],
    [-0.18171214031903005, -0.5130367783221641, 0.14961249768410406],
    [-0.1803380321303068, -0.754134522944207, 0.38351132353468753]
])

low = np.array([
    [-0.012466770624486201, -0.5759245278137418, 0.5509909865647694],
    [0.11158304737780994, -0.3490121087430091, 0.5721782034986289],
    [0.4589263853221871, -0.4051502591422182, 1.3644214536751718]
])

y = np.array([2, 1, 0])

for values, offset, color, marker, label in [
    (high, .13, HIGH, "o", "High income"),
    (low, -.13, LOW, "D", "Low income")
]:
    ax.errorbar(
        values[:, 0],
        y + offset,
        xerr=np.vstack([
            values[:, 0] - values[:, 1],
            values[:, 2] - values[:, 0]
        ]),
        fmt=marker,
        color=color,
        markersize=5,
        linewidth=1.5,
        capsize=4,
        label=label
    )

ax.axvline(
    0, color="#91A29B",
    linestyle="--", linewidth=1
)

ax.set_yticks(y, models)
ax.set_ylim(-.45, 2.45)
ax.set_xlim(-1, 1.6)
ax.grid(axis="x", alpha=.18)
ax.set_axisbelow(True)

ax.set_xlabel(
    "Estimated change in inactivity per additional park\n"
    "(percentage points)"
)

handles, labels = ax.get_legend_handles_labels()

fig.legend(
    handles, labels,
    loc="center",
    bbox_to_anchor=(0.5, 0.10),
    ncol=2,
    frameon=False
)

fig.text(
    0.5, 0.035,
    "95% uncertainty intervals; spatial lag estimates "
    "represent total impacts.",
    ha="center",
    fontsize=9,
    color="#526F65"
)

fig.canvas.draw()

# Match hover positions to the actual regression markers.
hover_b = []

pvalues = {
    "High Income": [0.0183, 0.2824, 0.5272],
    "Low Income": [0.9650, 0.6350, 0.3064]
}

for values, offset, group in [
    (high, .13, "High Income"),
    (low, -.13, "Low Income")
]:
    for i, (est, lower, upper) in enumerate(values):
        model = models[i].replace("\n", " ")

        label = (
            f"{model}\n"
            f"{group}\n"
            f"Estimate: {est:+.3f} pp/park\n"
            f"95% interval: [{lower:.3f}, {upper:.3f}]\n"
            f"p-value: {pvalues[group][i]:.4f}"
        )

        hover_b.append(
            hover_coordinates(fig, ax, est, y[i] + offset)
            + [label]
        )

assert len(hover_b) == 6

png_b = export(fig)

# --------------------------------------------------
# Synchronize all three locations
# --------------------------------------------------

static = ROOT / "static.html"
index = ROOT / "index.html"

static_html = static.read_text()
index_html = index.read_text()

updates = {}

# Synchronize hover data with the newly rendered images.
for name, points in [
    ("Figure_5A_Initial_Regression.png", hover_a),
    ("Figure_5B_Regression_Comparison.png", hover_b)
]:
    assert all(
        0 <= x <= 1 and 0 <= y <= 1
        for x, y, _ in points
    )

    pattern = (
        r"(<div class=\"hover-figure\" data-points=')"
        r"[^']*"
        r"('><img[^>]*src=\"visualizations/static/"
        + re.escape(name)
        + r"[^\"]*\")"
    )

    payload = html.escape(
        json.dumps(points, ensure_ascii=False),
        quote=True
    )

    index_html, count = re.subn(
        pattern,
        lambda m: m.group(1) + payload + m.group(2),
        index_html,
        flags=re.S
    )

    assert count == 1, f"Hover overlay not found: {name}"
    print(f"Aligned {len(points)} hover targets: {name}")

for name, data in [
    ("Figure_5A_Initial_Regression.png", png_a),
    ("Figure_5B_Regression_Comparison.png", png_b)
]:
    p = OUT / name

    old = base64.b64encode(p.read_bytes()).decode()
    new = base64.b64encode(data).decode()

    assert old in static_html, (
        f"Static image mismatch: {name}. "
        "No images have been overwritten."
    )

    static_html = static_html.replace(old, new)

    # Refresh the interactive website's image cache.
    version = hashlib.sha256(data).hexdigest()[:10]

    index_html = re.sub(
        re.escape("visualizations/static/" + name)
        + r"(?:\?v=[a-zA-Z0-9]+)?",
        "visualizations/static/" + name + "?v=" + version,
        index_html
    )

    updates[p] = data

# Remove previous temporary alignment workarounds.
pattern = (
    r'<style id="regression-figure-alignment">'
    r'.*?</style>'
)

index_html = re.sub(
    pattern, "", index_html, flags=re.S
)

static_html = re.sub(
    pattern, "", static_html, flags=re.S
)

updates[index] = index_html.encode()
updates[static] = static_html.encode()

for p, data in updates.items():
    p.write_bytes(data)
    print("Updated:", p.relative_to(ROOT))

print("Both regression figures regenerated and synchronized.")
