# Resilience Writeup

## Failure Modes

### 1. Microphone permission denied
If the browser cannot access the microphone, the app cannot record user audio.

Mitigation:
The user can enable microphone access through browser or system settings.

### 2. Ollama not running
If Ollama is not running, transcription may succeed but the LLM response will fail.

Mitigation:
Start Ollama with:

```bash
ollama serve
```

### 3. Piper TTS failure
If Piper fails to generate speech, the assistant text still appears on screen.

Mitigation:
The app separates text generation from speech synthesis, so the user can still read the response.

### 4. Slow first turn
The first turn may be slower because local models need to initialize.

Mitigation:
The latency analysis separates cold-start latency from warm-run latency.

### 5. Poor transcription quality
Smaller Whisper models are faster but may reduce transcription quality.

Mitigation:
The user can switch between `tiny.en`, `base.en`, and `small.en` depending on the speed/accuracy tradeoff.
