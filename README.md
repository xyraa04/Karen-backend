::: {align="center"}
# KAREN

### Your Personal AI Assistant

*A local-first AI assistant built to listen, understand conversations,
and grow into a capable personal companion.*

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)
![Ollama](https://img.shields.io/badge/LLM-Ollama-black)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)
![Status](https://img.shields.io/badge/Status-Active%20Development-orange)
:::

------------------------------------------------------------------------

## Overview

KAREN is a private, local-first personal AI assistant. It is being
developed around one shared AI backend that can be accessed through
multiple interfaces, including voice, web, desktop, and future
integrations.

The current voice prototype can:

1.  Listen for the wake phrase **"Hey KAREN"**.
2.  Capture a spoken command.
3.  Transcribe speech using faster-whisper.
4.  Send the transcribed text to the existing `ChatService`.
5.  Generate a response using a local Ollama model.
6.  Save the user message and assistant response in SQLite.

Responses currently appear in the terminal. Spoken responses through
text-to-speech are planned.

## Tech Stack

### Implemented

  Technology         Purpose
  ------------------ --------------------------------------------------
  Python 3.11        Main development language
  FastAPI            HTTP API for conversations and messages
  Ollama             Local LLM inference
  `llama3.2:3b`      Current local chat model
  Async SQLAlchemy   Asynchronous database access
  SQLite             Local conversation and message storage
  Vosk               Wake-phrase recognition with constrained grammar
  `sounddevice`      Microphone audio capture
  faster-whisper     Speech-to-text
  NumPy              Audio array processing
  SciPy              Audio resampling and signal processing

### Planned

  -----------------------------------------------------------------------
  Technology / capability             Planned purpose
  ----------------------------------- -----------------------------------
  Piper TTS                           Offline text-to-speech

  Desktop UI framework                Desktop application

  Memory components                   Long-term memory and retrieval

  Tool integrations                   Controlled local actions and
                                      external capabilities
  -----------------------------------------------------------------------

> Planned items are not part of the current working implementation.

## Architecture

KAREN is designed around a shared application backend with multiple ways
to interact with it.

``` text
                         KAREN
                           |
          +----------------+----------------+
          |                |                |
     Voice Runtime      Web Client      Future Clients
          |                |           Desktop / Mobile
   Microphone Input     FastAPI API
          |
   Wake Phrase: Vosk
          |
   Speech-to-Text
   faster-whisper
          |
          +----------------+
                           |
                       ChatService
                           |
          +----------------+----------------+
          |                |                |
    Context Builder   Prompt Builder   Conversation
                                      Repository
          |                |                |
          +----------------+----------------+
                           |
                      OllamaClient
                           |
                    Local Ollama Model
                           |
                     Assistant Reply
                           |
                    SQLite Database
```

### Main Components

**Voice Runtime**

Coordinates live voice interaction. It reads microphone frames, checks
for the wake phrase, captures a command, sends audio to Whisper, and
passes the resulting text to `ChatService`.

**FastAPI**

Exposes HTTP endpoints for external clients. Current capabilities
include creating, listing, retrieving, and deleting conversations,
sending messages, and retrieving conversation messages.

**ChatService**

The shared application service that validates a conversation, saves the
user message, retrieves conversation history, builds context and a
prompt, calls Ollama, saves the assistant response, and returns it.

**Context and Prompt Management**

Separate modules handle context construction, context token budgeting,
prompt building, and token counting.

**Database**

SQLite stores conversations and messages. Voice interactions are stored
as transcribed text. Temporary WAV audio is deleted after transcription;
permanent audio recording is not currently implemented.

## How the Conversation Flow Works

### Voice

``` text
Start KAREN
    |
Create a conversation (unless an existing ID is supplied)
    |
Listen for "Hey KAREN"
    |
Capture spoken command
    |
Transcribe audio with Whisper
    |
Call ChatService(conversation_id, message)
    |
Save user message
    |
Build context and generate response with Ollama
    |
Save assistant response
    |
Display response
    |
Return to wake-phrase listening
```

The same conversation ID is reused throughout the current runtime
session. Starting KAREN without an ID creates a new conversation. An
existing conversation can be continued by supplying its ID.

### API

``` text
Client
  |
FastAPI conversation/message routes
  |
ChatService
  |
ConversationRepository + Context Components
  |
OllamaClient
  |
SQLite
```

The voice runtime calls `ChatService` directly. It does not send an HTTP
request to its own FastAPI routes. The API and voice runtime are
separate entry points into shared application logic.

## Project Structure

High-level view of the backend:

``` text
app/
├── ai/
│   └── ollama_client.py
├── api/
│   └── routes/
│       ├── health.py
│       ├── conversation_route.py
│       └── message_route.py
├── context/
│   ├── context_builder.py
│   ├── context_budget_manager.py
│   ├── prompt_builder.py
│   └── token_counter.py
├── core/
│   ├── config.py
│   └── prompts.py
├── db/
│   ├── models/
│   ├── base.py
│   └── database.py
├── repository/
│   └── conversation_repository.py
├── schemas/
├── services/
│   ├── chat_service.py
│   └── conversation_service.py
├── speech/
│   ├── models/
│   ├── audio_processor.py
│   ├── micro_phone.py
│   ├── wake_word_detector.py
│   ├── whisper_client.py
│   └── voice_runtime.py
├── main.py
└── run_karen.py
```

The exact structure may evolve as development continues.

## Running KAREN

### Prerequisites

-   Python 3.11
-   Ollama installed and running
-   A local Ollama model pulled
-   A working microphone

### Setup

``` bash
python3.11 -m venv .karen
source .karen/bin/activate
pip install -r requirements.txt
```

Make sure the configured Ollama model is available. For example:

``` bash
ollama pull llama3.2:3b
```

Configure the project's environment/settings, including the Ollama host,
model, database URL, and context settings.

### Start the voice assistant

From the backend project root:

``` bash
python -m app.run_karen
```

To continue an existing conversation:

``` bash
python -m app.run_karen --conversation-id YOUR_CONVERSATION_ID
```

Press `Ctrl+C` to stop the voice runtime.

### Start the API server

``` bash
uvicorn app.main:app --reload
```

The API server and voice runtime are separate processes. They can use
the same configured database, but the voice runtime does not need to
call the API over HTTP.

## Current Project Status

  Capability                                  Status
  ------------------------------------------- -------------------
  FastAPI backend and lifecycle               Implemented
  Conversation creation and management        Implemented
  Message persistence                         Implemented
  Ollama integration                          Implemented
  Context building and token budgeting        Implemented
  Microphone audio capture                    Implemented
  "Hey KAREN" wake-phrase detection           Working prototype
  Whisper speech-to-text                      Integrated
  Voice runtime calling `ChatService`         Working prototype
  Spoken responses through TTS                Planned
  Persistent active-conversation management   Planned
  Long-term personal memory                   Planned
  Desktop and mobile interfaces               Planned

The wake-phrase implementation uses Vosk speech recognition with a
constrained grammar. It is a working prototype, not a dedicated
low-power wake-word engine. False activations, background noise, and
microphone behavior may need further tuning.

## Future Roadmap

### 1. Complete Voice Interaction

-   Integrate offline text-to-speech using Piper.
-   Make KAREN speak generated responses.
-   Tune microphone capture and silence detection.
-   Improve wake-phrase reliability and reduce false activations.
-   Handle empty or inaccurate transcriptions more gracefully.

### 2. Conversation Management

-   Introduce a dedicated `ConversationManager`.
-   Support creating, selecting, switching, and ending conversations.
-   Persist the active conversation across runtime restarts.
-   Allow voice, web, and desktop clients to access the same
    conversation history.

### 3. Personal Memory

-   Design a memory layer separate from ordinary conversation history.
-   Store useful long-term facts and preferences.
-   Retrieve relevant memories when building context.
-   Give the user control over what KAREN remembers.

### 4. Desktop Application

-   Build a desktop interface for chat and voice.
-   Display conversation history.
-   Provide controls for microphone, voice mode, and settings.
-   Connect the interface to the shared backend.

### 5. Tools and Automation

-   Add a controlled tool-execution layer.
-   Enable useful local computer actions.
-   Add integrations when needed.
-   Introduce permission checks and safeguards for actions.

### 6. Additional Interfaces

-   Explore mobile access.
-   Consider browser or developer-tool integrations.
-   Keep all interfaces connected to the same conversation and
    application services.

## Design Principles

-   **Local-first:** Prefer local models and offline components where
    practical.
-   **Modular:** Keep voice, API, context, database, and AI
    responsibilities separate.
-   **Reusable:** Multiple interfaces should share the same application
    services.
-   **Incremental:** Build and verify one capability at a time.
-   **User-controlled:** Memory, tools, and automation should have clear
    controls.
-   **No duplicated brains:** Voice, web, and desktop should not become
    separate chat systems.

------------------------------------------------------------------------

::: {align="center"}
### KAREN

*One assistant. Multiple interfaces. A continuously evolving system.*
:::
