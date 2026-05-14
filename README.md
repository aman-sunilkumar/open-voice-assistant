
## Performance Results

The first successful cold-start run completed in 30.5 seconds. The largest bottleneck was local ASR, which took 22.2 seconds because the Whisper model had to initialize on the first run.

After the first run, warm-run performance improved significantly. The normal warm-run latency profile shows that local ASR completes in roughly one second, while the local LLM is the primary latency bottleneck.

### Warm-Run Latency Summary

See the generated latency files:

- `eval/warm_latency_summary.md`
- `eval/warm_latency_summary.csv`
- `eval/warm_latency_bar.html`

### Key Finding

The biggest optimization insight was separating cold-start latency from warm-run latency. The first run looked slow because local models had to initialize, but repeated runs showed much better real-world performance.

### Warm-Run Latency Chart

![Warm-run latency chart](assets/warm_latency_bar.png)

## Project Summary

This project implements a fully local open-source voice assistant. The browser records user speech, sends the audio to a FastAPI backend, converts it to WAV with FFmpeg, transcribes it locally with faster-whisper, generates a response through Ollama, synthesizes speech with Piper TTS, and sends the generated audio back to the browser.

The system avoids paid APIs entirely and keeps the full ASR → LLM → TTS pipeline local.
