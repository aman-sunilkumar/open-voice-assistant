import asyncio
import json
import time
import uuid
from pathlib import Path
from server.audio import webm_to_wav
from server.asr import transcribe_audio
from server.llm import ask_ollama
from server.tts import synthesize_speech
from server.instrumentation import TurnTimer
class VoiceSession:
    def __init__(self, ws):
        self.ws = ws
        self.session_id = uuid.uuid4().hex[:10]
        self.turn_id = 0
        self.record_dir = Path("recordings") / self.session_id
        self.record_dir.mkdir(parents=True, exist_ok=True)
        self.current_audio_file = None
    async def send(self, payload):
        await self.ws.send_text(json.dumps(payload))
    async def start_turn(self):
        self.turn_id += 1
        self.current_audio_file = self.record_dir / f"turn_{self.turn_id}.webm"
        self.current_audio_file.write_bytes(b"")
        await self.send({
            "type": "status",
            "text": f"Recording turn {self.turn_id}...",
        })
    async def receive_audio_chunk(self, chunk: bytes):
        if self.current_audio_file is None:
            return
        with self.current_audio_file.open("ab") as f:
            f.write(chunk)
    async def stop_turn(self):
        if self.current_audio_file is None:
            await self.send({"type": "error", "text": "No active recording."})
            return
        timer = TurnTimer()
        timer.mark("user_recording_stop")
        webm_path = str(self.current_audio_file)
        wav_path = str(self.record_dir / f"turn_{self.turn_id}.wav")
        tts_path = str(self.record_dir / f"turn_{self.turn_id}_assistant.wav")
        try:
            await self.send({"type": "status", "text": "Converting audio..."})
            await asyncio.to_thread(webm_to_wav, webm_path, wav_path)
            timer.mark("audio_converted")
            await self.send({"type": "status", "text": "Transcribing locally..."})
            transcript = await asyncio.to_thread(transcribe_audio, wav_path)
            timer.mark("asr_complete")
            await self.send({"type": "final", "text": transcript})
            if not transcript:
                await self.send({
                    "type": "assistant_text",
                    "text": "I could not hear that clearly. Please try again.",
                })
                return
            await self.send({"type": "status", "text": "Thinking locally..."})
            answer = await ask_ollama(transcript)
            timer.mark("llm_complete")
            await self.send({"type": "assistant_text", "text": answer})
            await self.send({"type": "status", "text": "Generating speech locally..."})
            await asyncio.to_thread(synthesize_speech, answer, tts_path)
            timer.mark("tts_complete")
            audio_bytes = Path(tts_path).read_bytes()
            await self.ws.send_bytes(audio_bytes)
            timer.mark("audio_sent")
            metrics = timer.report()
            timer.persist(str(self.record_dir / f"turn_{self.turn_id}_metrics.json"))
            with (self.record_dir / "events.jsonl").open("a") as f:
                f.write(json.dumps({
                    "ts": time.time(),
                    "turn_id": self.turn_id,
                    "transcript": transcript,
                    "answer": answer,
                    "metrics": metrics,
                }) + "\n")
            await self.send({"type": "metrics", "data": metrics})
            await self.send({"type": "status", "text": "Ready."})
        except Exception as e:
            await self.send({"type": "error", "text": str(e)})
        finally:
            self.current_audio_file = None
