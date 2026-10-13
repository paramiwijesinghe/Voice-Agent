"""Web version of the voice agent.

The browser records the microphone and speaks the reply.
This server (running in Docker) does the thinking:
    audio -> Whisper (text) -> OpenAI (answer) -> text back to browser
"""

import asyncio
import json
import tempfile
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse

from config import RECORDINGS_DIR
from services.llm_service import LLMService
from services.stt_service import STTService

STATIC_DIR = Path(__file__).resolve().parent / "static"

# Ignore recordings smaller than this (almost certainly an accidental tap).
MIN_AUDIO_BYTES = 2000


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load the Whisper model once, when the server starts.
    app.state.stt = await asyncio.to_thread(STTService)
    print("\nVoice agent web server is ready: http://localhost:8000\n")
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/")
async def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
async def health():
    return {"status": "ok"}


async def send(ws: WebSocket, **message):
    await ws.send_text(json.dumps(message))


@app.websocket("/ws")
async def voice_socket(ws: WebSocket):
    await ws.accept()

    stt: STTService = ws.app.state.stt
    llm = LLMService()  # each browser tab gets its own conversation

    try:
        while True:
            data = await ws.receive()

            if data["type"] == "websocket.disconnect":
                break

            # Browser sends text control messages and binary audio.
            if data.get("text") is not None:
                try:
                    msg = json.loads(data["text"])
                except ValueError:
                    continue
                if msg.get("type") == "reset":
                    llm = LLMService()
                    await send(ws, type="status", text="Conversation cleared.")
                continue

            audio = data.get("bytes")
            if not audio:
                continue

            if len(audio) < MIN_AUDIO_BYTES:
                await send(ws, type="error", text="Recording too short. Try again.")
                continue

            await handle_audio(ws, stt, llm, audio)

    except WebSocketDisconnect:
        pass


async def handle_audio(ws: WebSocket, stt: STTService, llm: LLMService, audio: bytes):
    RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)

    # Save to a temp file so Whisper (via PyAV) can decode webm/ogg/mp4.
    with tempfile.NamedTemporaryFile(
        dir=RECORDINGS_DIR, suffix=".webm", delete=False
    ) as tmp:
        tmp.write(audio)
        path = tmp.name

    try:
        await send(ws, type="status", text="Transcribing...")
        try:
            transcript = await asyncio.to_thread(stt.transcribe_file, path)
        except Exception as exc:
            print(f"STT error: {type(exc).__name__}: {exc}")
            await send(ws, type="error", text=f"Could not read the audio ({type(exc).__name__}).")
            return

        if not transcript:
            await send(ws, type="error", text="No speech recognized. Please try again.")
            return

        print(f"You: {transcript}")
        await send(ws, type="transcript", text=transcript)

        await send(ws, type="status", text="Thinking...")
        try:
            answer = await asyncio.to_thread(llm.generate_response, transcript)
        except Exception as exc:
            print(f"LLM error: {type(exc).__name__}: {exc}")
            answer = "I'm having trouble generating a response. Please try again."

        print(f"Assistant: {answer}")
        await send(ws, type="reply", text=answer)
    finally:
        Path(path).unlink(missing_ok=True)
