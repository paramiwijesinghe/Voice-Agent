"""FastAPI Web server for the basic voice agent.

The browser records the microphone and speaks the reply.
This server does the thinking:
    audio -> Whisper (text) -> OpenAI (answer) -> text back to browser
"""

import asyncio
import json
import logging
import tempfile
from contextlib import asynccontextmanager
from pathlib import Path

try:
    from fastapi import FastAPI, WebSocket, WebSocketDisconnect
    from fastapi.responses import FileResponse
except ImportError:
    # Graceful fallback if fastapi is not yet installed in a minimal environment
    FastAPI = None
    WebSocket = None
    WebSocketDisconnect = Exception
    FileResponse = None

from core.config import config
from modules.basic_agent.services.llm_service import LLMService
from modules.basic_agent.services.stt_service import STTService

logger = logging.getLogger("basic-voice-agent")

STATIC_DIR = config.BASE_DIR / "static"
MIN_AUDIO_BYTES = 2000

if FastAPI is not None:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        # Load the Whisper model once, when the server starts.
        app.state.stt = await asyncio.to_thread(STTService)
        logger.info("Voice agent web server is ready: http://localhost:%s", config.SERVER_PORT)
        yield


    app = FastAPI(title="Basic Voice Agent Server", lifespan=lifespan)


    @app.get("/")
    async def index():
        return FileResponse(STATIC_DIR / "index.html")


    @app.get("/health")
    async def health():
        return {"status": "ok", "mode": "basic"}


    @app.get("/api/mode")
    async def get_mode():
        return {"mode": "basic"}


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
        config.RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)

        with tempfile.NamedTemporaryFile(
            dir=config.RECORDINGS_DIR, suffix=".webm", delete=False
        ) as tmp:
            tmp.write(audio)
            path = tmp.name

        try:
            await send(ws, type="status", text="Transcribing...")
            try:
                transcript = await asyncio.to_thread(stt.transcribe_file, path)
            except Exception as exc:
                logger.error("STT error: %s: %s", type(exc).__name__, exc)
                await send(ws, type="error", text=f"Could not read the audio ({type(exc).__name__}).")
                return

            if not transcript:
                await send(ws, type="error", text="No speech recognized. Please try again.")
                return

            logger.info("User: %s", transcript)
            await send(ws, type="transcript", text=transcript)

            await send(ws, type="status", text="Thinking...")
            try:
                answer = await asyncio.to_thread(llm.generate_response, transcript)
            except Exception as exc:
                logger.error("LLM error: %s: %s", type(exc).__name__, exc)
                answer = "I'm having trouble generating a response. Please try again."

            logger.info("Assistant: %s", answer)
            await send(ws, type="reply", text=answer)
        finally:
            Path(path).unlink(missing_ok=True)
else:
    app = None
