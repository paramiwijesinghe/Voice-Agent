# Basic Voice Agent

A push-to-talk voice assistant. You click a microphone button in your browser, speak, click again, and the assistant answers on screen and out loud.

```
 BROWSER (your PC)                          DOCKER CONTAINER
 ┌───────────────────┐   audio (WebSocket)  ┌────────────────────────────┐
 │ static/index.html │ ───────────────────► │ server.py (FastAPI)        │
 │  - records mic    │                      │  1. Whisper: voice → text  │
 │  - shows chat     │ ◄─────────────────── │  2. OpenAI: text → answer  │
 │  - speaks reply   │   text (WebSocket)   │  3. send text back         │
 └───────────────────┘                      └────────────────────────────┘
```

The container never touches your microphone or speakers. The browser does that, which is why this works in Docker.

## Quick start (Docker)

1. Put your key in `.env`:
   ```
   OPENAI_API_KEY=sk-...
   # optional
   OPENAI_MODEL=gpt-5-mini
   WHISPER_MODEL=base
   ```
2. Run:
   ```
   docker compose up --build
   ```
3. Wait for `Voice agent web server is ready` (the first start downloads the Whisper model, so it takes a minute).
4. Open **http://localhost:8000** (use `localhost`, not an IP address, or the browser will block the microphone).
5. Click the microphone, allow access, speak, click again to send.

## Project layout

| File | Purpose |
|---|---|
| `server.py` | Web server. Serves the page at `/` and a WebSocket at `/ws`. Receives audio, transcribes, asks the LLM, returns text. One conversation per browser tab. |
| `static/index.html` | The whole front end: mic recording (MediaRecorder), chat view, spoken replies (browser `speechSynthesis`). |
| `services/stt_service.py` | Whisper speech-to-text. `transcribe_file()` is used by the web server; `record_and_transcribe()` is the old terminal-mode recorder. |
| `services/llm_service.py` | OpenAI chat with a rolling history (system prompt + last 10 messages). |
| `services/tts_service.py`, `assistant.py`, `main.py` | Old terminal mode (see below). Not used by the web server. |
| `config.py` | Loads `.env`; model names, history size, system prompt. Raises at import if `OPENAI_API_KEY` is missing. |
| `Dockerfile`, `docker-compose.yml` | Python 3.11 image running uvicorn on port 8000; a named volume caches the Whisper model. |
| `requirements.txt` | Web/Docker dependencies. `requirements-terminal.txt` adds the audio libraries for terminal mode. |
| `recordings/` | Temporary uploaded audio (deleted after each turn). |

## Message protocol (browser ↔ server)

Browser → server: a binary message is a recording (webm/opus or mp4); a JSON `{"type":"reset"}` clears the conversation.

Server → browser (JSON): `status` (progress text), `transcript` (what you said), `reply` (the answer), `error` (something to show the user).

## Terminal mode (no Docker)

Still works on a PC with a microphone:

```
pip install -r requirements-terminal.txt
python main.py
```

## Troubleshooting

- **Mic button does nothing / "Microphone blocked":** use `http://localhost:8000` and allow the microphone in the address bar.
- **"Disconnected - retrying":** the container is still starting (Whisper loading) or has stopped. Check `docker compose logs -f`.
- **"No speech recognized":** you spoke too quietly or too briefly. Voice-activity filtering drops silence.
- **LLM error in the logs:** check `OPENAI_API_KEY` and `OPENAI_MODEL` in `.env`.
- **No spoken reply:** tick "Speak replies aloud" and check the browser tab isn't muted.
- **Change after editing code:** `docker compose up --build`.

## Gotchas for future development

- `requirements.txt` pins `av<17`. The newest `av` breaks faster-whisper's audio decoding, which would make every recording fail. Remove the pin only after checking faster-whisper supports it.
- Whisper and the LLM calls are blocking, so `server.py` runs them with `asyncio.to_thread`. Keep it that way or the server freezes while transcribing. A lock allows one transcription at a time.
- `LLMService` uses `max_completion_tokens` (default 2000) and `reasoning_effort` (default `low`). Reasoning models spend the token budget on hidden thinking; too small a budget gives an empty answer (`finish reason: length`). If you switch to a non-reasoning model such as gpt-4o, set `REASONING_EFFORT=` (empty) in `.env`.
- The `.env` file is git-ignored and docker-ignored. Never put the key in compose or the image.
- Original "Docker has no microphone" issue: Docker Desktop on Windows cannot pass audio devices to containers, which is why audio moved to the browser.

## Ideas for next steps

- Stream audio and show partial text while speaking.
- Auto-stop when the user stops talking (voice-activity detection in the browser).
- Better voice: OpenAI TTS, sent back as audio for the page to play.
- Larger Whisper model (`small`) for accuracy; add a password if exposed beyond your PC.
- Tests for `server.py` (the WebSocket flow is easy to test with stubbed STT/LLM).
