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

# Exclude cold-start / abnormal ASR runs where ASR took more than 5 seconds
asr_col = "audio_converted -> asr_complete"
if asr_col in df.columns:
    warm_df = df[df[asr_col] < 5000].copy()
else:
    warm_df = df.copy()

if warm_df.empty:
    raise ValueError("No warm-run rows found after filtering.")

summary = warm_df.describe(percentiles=[0.5, 0.95]).T[["50%", "95%"]]
summary = summary.rename(columns={"50%": "P50_ms", "95%": "P95_ms"})
summary = summary.round(2)

label_map = {
    "user_recording_stop -> audio_converted": "Audio conversion",
    "audio_converted -> asr_complete": "Local ASR",
    "asr_complete -> llm_complete": "Local LLM",
    "llm_complete -> tts_complete": "Local TTS",
    "tts_complete -> audio_sent": "Audio send",
}

summary.index = [label_map.get(x, x) for x in summary.index]

print("\nWarm-Run Latency Summary:")
print(summary)

summary.to_csv("eval/warm_latency_summary.csv")

with open("eval/warm_latency_summary.md", "w") as f:
    f.write("# Warm-Run Latency Summary\n\n")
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
    title="Warm-Run Local Voice Assistant Latency",
    xaxis_title="Pipeline Component",
    yaxis_title="Latency in Milliseconds",
    barmode="group",
    height=650,
)

fig.write_html("eval/warm_latency_bar.html")

print("\nSaved:")
print("- eval/warm_latency_summary.csv")
print("- eval/warm_latency_summary.md")
print("- eval/warm_latency_bar.html")
