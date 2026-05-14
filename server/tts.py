import os
import subprocess
from pathlib import Path
def synthesize_speech(text: str, output_path: str) -> str:
    model_path = os.getenv("PIPER_MODEL", "models/voices/en_US-lessac-medium.onnx")
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    commands = [
        ["piper", "--model", model_path, "--output_file", str(output)],
        ["python", "-m", "piper", "--model", model_path, "--output_file", str(output)],
    ]
    last_error = None
    for cmd in commands:
        try:
            subprocess.run(
                cmd,
                input=text.encode("utf-8"),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=True,
            )
            return str(output)
        except Exception as e:
            last_error = e
    raise RuntimeError(f"Piper failed: {last_error}")
