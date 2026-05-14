# Optimization Log

## Baseline Cold Start

The first successful end-to-end run completed in 30.5 seconds.

Latency breakdown:

- Audio conversion: 154 ms
- ASR: 22,203 ms
- LLM: 6,438 ms
- TTS: 1,704 ms
- Audio send: 25 ms
- Total: 30,525 ms

## Bottleneck Identified

The largest bottleneck was local ASR. The first run spent 22.2 seconds in transcription, which represented roughly 73% of total latency.

## Root Cause

The high first-run latency was caused by cold-start behavior:

- Whisper model download/load
- local model initialization
- Ollama warmup
- first-time local inference overhead

## Warm Run Result

Without changing the code, the second run completed in 6.34 seconds.

Latency breakdown:

- Audio conversion: 530 ms
- ASR: 999 ms
- LLM: 2,920 ms
- TTS: 1,864 ms
- Audio send: 29 ms
- Total: 6,341 ms

## Improvement

Total latency improved from 30.5 seconds to 6.34 seconds, a 79.2% improvement.

ASR latency improved from 22.2 seconds to 1.0 second, a 95.5% improvement.

## Key Learning

For local AI systems, cold-start latency can dominate first-turn performance. Measuring warm-run latency separately from cold-start latency gives a more accurate view of real user experience.
