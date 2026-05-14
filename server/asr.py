import os
from faster_whisper import WhisperModel
_model = None
def get_model():
    global _model
    if _model is None:
        model_name = os.getenv("WHISPER_MODEL", "base.en")
        _model = WhisperModel(
            model_name,
            device="cpu",
            compute_type="int8",
        )
    return _model
def transcribe_audio(wav_path: str) -> str:
    model = get_model()
    segments, info = model.transcribe(
        wav_path,
        beam_size=1,
        vad_filter=True,
    )
    text = " ".join(segment.text.strip() for segment in segments).strip()
    return text
