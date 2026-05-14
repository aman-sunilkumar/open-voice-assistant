import json
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go

recordings = Path("recordings")
rows = []

for events_file in recordings.glob("*/events.jsonl"):
    for line in events_file.read_text().splitlines():
        if not line.strip():
            continue

        row = json.loads(line)
        metrics = row.get("metrics", {})
        deltas = metrics.get("deltas", {})

        if deltas:
            rows.append(deltas)

if not rows:
    raise ValueError("No latency data found. Use the app for a few turns first.")

df = pd.DataFrame(rows).fillna(0)

summary = df.describe(percentiles=[0.5, 0.95]).T[["50%", "95%"]]
summary = summary.rename(columns={"50%": "P50_ms", "95%": "P95_ms"})
summary = summary.round(2)

print("\nLatency Summary:")
print(summary)

summary.to_csv("eval/latency_summary.csv")

with open("eval/latency_summary.md", "w") as f:
    f.write("# Latency Summary\n\n")
    f.write(summary.to_markdown())

fig = go.Figure()

fig.add_trace(go.Bar(
    x=summary.index,
    y=summary["P50_ms"],
    name="P50"
))

fig.add_trace(go.Bar(
    x=summary.index,
    y=summary["P95_ms"],
    name="P95"
))

fig.update_layout(
    title="Local Voice Assistant Latency by Component",
    xaxis_title="Pipeline Component",
    yaxis_title="Latency in Milliseconds",
    barmode="group",
    xaxis_tickangle=-25,
    height=650,
)

fig.write_html("eval/latency_bar.html")

print("\nSaved:")
print("- eval/latency_summary.csv")
print("- eval/latency_summary.md")
print("- eval/latency_bar.html")
