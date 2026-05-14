import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from server.orchestrator import VoiceSession
load_dotenv()
app = FastAPI()
@app.get("/")
def root():
    return FileResponse("client/index.html")
app.mount("/static", StaticFiles(directory="client"), name="static")
@app.websocket("/ws")
async def ws_endpoint(websocket: WebSocket):
    await websocket.accept()
    session = VoiceSession(websocket)
    try:
        while True:
            msg = await websocket.receive()
            if "text" in msg and msg["text"] is not None:
                data = json.loads(msg["text"])
                if data["type"] == "start_turn":
                    await session.start_turn()
                elif data["type"] == "stop_turn":
                    await session.stop_turn()
            elif "bytes" in msg and msg["bytes"] is not None:
                await session.receive_audio_chunk(msg["bytes"])
    except WebSocketDisconnect:
        pass
