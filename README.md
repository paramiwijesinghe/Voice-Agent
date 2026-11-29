# Voice Agent (Basic & LiveKit Multi-Mode)

A modular, production-ready Voice Agent engineered with **Clean Architecture**. The application supports running either a **Push-to-Talk Web Voice Agent** (via FastAPI + Whisper + OpenAI) or a **Real-Time LiveKit WebRTC Voice Agent** (AI Interviewer).

Switch between modes seamlessly with a single parameter in `.env` or via CLI!

---

## Architecture Overview

The codebase is organized following Clean Architecture principles, ensuring modularity, testability, and clear separation of concerns:

```
voice-agent/
├── core/                        # Cross-cutting infrastructure & settings
│   ├── config.py                # Environment loading (.env), validation & settings
│   ├── constants.py             # AgentMode enum (BASIC, LIVEKIT)
│   └── logging.py               # Structured production logging
├── domain/                      # Enterprise business logic & abstractions
│   ├── interfaces/
│   │   ├── agent_runner.py      # Abstract BaseAgentRunner interface
│   │   └── evaluation.py        # Abstract EvaluationService & Repository interfaces
│   └── models/
│       ├── conversation.py      # Domain models (Message, AgentState)
│       └── evaluation.py        # InterviewEvaluationReport, ScoreCategory, Evidence
├── modules/                     # Isolated implementations
│   ├── basic_agent/             # Module: Push-to-Talk Voice Agent
│   │   ├── runner.py            # BasicAgentRunner (runs uvicorn FastAPI server)
│   │   ├── server.py            # FastAPI WebSocket server & endpoints
│   │   ├── terminal_app.py      # Terminal mode voice assistant
│   │   └── services/            # Services: Whisper STT, OpenAI LLM, pyttsx3 TTS
│   ├── livekit_agent/           # Module: LiveKit WebRTC Voice Agent
│   │   ├── prompts.py           # Comprehensive AI Interviewer instructions & stages
│   │   ├── agent.py             # DefaultAgent (AgentSession, EndCallTool, greetings)
│   │   ├── web_server.py        # LiveKit Web server (token & reports API)
│   │   └── runner.py            # LiveKitAgentRunner (AgentServer, inference, evaluation trigger)
│   └── evaluation/              # Module: Candidate Answer Evaluation
│       ├── service.py           # LangChain & OpenAI assessment engine
│       └── repository.py        # JSON report storage and retrieval
├── reports/                     # Persistent storage for recruiter evaluation reports
├── static/
│   └── index.html               # Web UI (push-to-talk, WebRTC call, & Recruiter Report Modal)
├── main.py                      # Unified application entry point
├── Dockerfile                   # Multi-mode production Dockerfile
├── docker-compose.yml           # Docker Compose definition with caching
├── .env.example                 # Template for configuration & secrets
└── requirements.txt             # Project dependencies
```

---

## Modes of Operation

### 1. Basic Voice Agent (`AGENT_MODE=basic`)
- **Transport**: Web browser pushes audio to WebSocket (`/ws`).
- **Processing**: Local Whisper speech recognition -> OpenAI response generation -> Browser TTS.
- **Port**: Serves web UI on `http://localhost:8000`.

### 2. LiveKit Agent (`AGENT_MODE=livekit`)
- **Transport**: WebRTC room connection via LiveKit Cloud / Server.
- **Role**: Intelligent AI Job Interviewer conducting structured candidate assessments.
- **Capabilities**:
  - Direct speech-to-speech RealtimeModel (`google/gemini-3.8-live` with `Puck` voice)
  - End-to-end low-latency conversational audio streaming
  - AI-coustics noise cancellation (`ai_coustics.audio_enhancement`)
  - EndCallTool integration
  - Pre-Interview Job Description (JD) configuration & template selection
  - Automatic Interview Evaluation Report generation on call completion

---

## Job Description (JD) Driven Interviews

Before launching an interview session on `http://localhost:8000`, the recruiter or hiring manager can specify:

1. **Target Position / Job Title** (e.g. `Senior Python & AI Engineer`)
2. **Full Job Description & Requirements** (responsibilities, required tech stack, scenario challenges)
3. **Candidate Name**
4. **Quick Presets**: Select from pre-configured industry templates (Python AI, Full Stack React/Node, Cloud DevOps/SRE, Technical Product Manager) or enter any custom JD.

### How the Agent Uses the JD:
- **Tailored Greeting**: Greets the candidate and introduces itself as interviewing for the specific position.
- **Role-Specific Questioning**: Dynamically focuses questions on the core technologies, scenarios, and responsibilities outlined in the JD.
- **Scenario Dilemmas**: Generates realistic workplace challenges matching the actual job description.
- **Suitability Assessment**: The post-interview evaluation report directly scores and assesses how well the candidate meets the specific JD requirements.

---

## Candidate Evaluation & Recruiter Reports

When an interview concludes, the **Interview Evaluation Service** (built with LangChain & OpenAI) evaluates the transcript against role requirements:

- **Scores**: Overall score (0-100) and weighted competency scores:
  - Role-Specific Technical Knowledge
  - Problem-Solving & Critical Thinking
  - Scenario-Based & Practical Application
  - Communication & Professional Demeanor
- **Evidence**: Detailed breakdown of every interview question, candidate response, assessor notes, and individual question score.
- **Strengths**: Bulleted analysis of key candidate competencies observed.
- **Weaknesses**: Identified gaps and areas for development.
- **Recommendations for the Recruiter**: Actionable guidance including hiring recommendation (`Strong Hire`, `Hire`, `Leaning Hire`, `Do Not Hire`), executive summary, and suggested round-2 focus areas.
- **Recruiter UI**: Accessible directly via the **"📊 Recruiter Reports"** button or **"📄 View Report"** prompt on `http://localhost:8000`. Reports can also be exported or printed.

---

## Configuration & Environment Variables

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Set your configuration and secrets in `.env`:

```env
# Switch mode here: 'basic' or 'livekit'
AGENT_MODE=basic

# OpenAI Credentials (required for 'basic' mode)
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
WHISPER_MODEL=base

# LiveKit Credentials (required for 'livekit' mode)
LIVEKIT_URL=wss://your-project.livekit.cloud
LIVEKIT_API_KEY=your_livekit_api_key
LIVEKIT_API_SECRET=your_livekit_api_secret
LIVEKIT_AGENT_NAME=cv-interviewer-119b
```

> **Security Note**: All secrets remain strictly in `.env` (which is `.gitignore`d and `.dockerignore`d). Never commit API keys or credentials.

---

## Running the Application

### Option A: Unified Entrypoint (`main.py`)

Run using the mode configured in `.env`:
```bash
python main.py
```

Or explicitly override the mode via CLI:
```bash
# Run in Basic Agent mode:
python main.py --mode basic

# Run in LiveKit Agent mode:
python main.py --mode livekit
```

### Option B: Docker & Docker Compose (Recommended for Production)

1. Build and start the container:
   ```bash
   docker compose up --build
   ```
2. When running in `basic` mode:
   - Open **http://localhost:8000** in your browser.
   - Click the microphone button, allow microphone access, speak, and click again to receive the answer.
3. When running in `livekit` mode:
   - Set `AGENT_MODE=livekit` in `.env`.
   - The container connects directly to your LiveKit Cloud/Server as a worker ready to handle incoming sessions.

---

## Backward Compatibility

Existing scripts, import paths, and commands remain fully compatible:
- `uvicorn server:app --host 0.0.0.0 --port 8000` continues to work.
- `from services.llm_service import LLMService` continues to work.
- `from assistant import VoiceAssistant` continues to work.
