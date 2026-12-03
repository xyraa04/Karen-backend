# 👾 KAREN

### Your private, local-first AI voice assistant.

KAREN is a personal AI assistant designed to run locally on your machine. Powered by Ollama, she can understand voice commands, maintain conversation history, and respond using natural speech.

The goal is simple: build an intelligent desktop companion that feels natural to interact with while keeping AI processing and personal data under your control.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)
![Ollama](https://img.shields.io/badge/LLM-Ollama-black)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)
![Status](https://img.shields.io/badge/Status-Active%20Development-orange)

---

## ✨ What is KAREN?

KAREN is being developed as a local-first voice assistant with a modular architecture.

Instead of relying entirely on cloud-based AI services, KAREN uses locally running models and speech-processing components to handle conversations.

The long-term vision is to turn KAREN into a personal AI companion that can interact with the desktop, perform useful tasks, remember context, and eventually communicate with physical robots.

## 🧠 Current Features

| Feature               | Description                                           | Status      |
| --------------------- | ----------------------------------------------------- | ----------- |
| Local AI inference    | Generate responses using Ollama                       | Implemented |
| Voice activation      | Activate using "Hey KAREN"                            | Implemented |
| Speech recognition    | Convert voice commands into text using Faster-Whisper | Implemented |
| Voice output          | Generate speech using Piper TTS                       | Integrated  |
| Voice selection       | Amy medium voice model                                | Configured  |
| Conversation history  | Store conversations using SQLite                      | Implemented |
| Async backend         | Asynchronous application architecture                 | Implemented |
| Silence detection     | Detect when the user finishes speaking                | Implemented |
| Command timeout       | Handle situations where no speech follows activation  | Implemented |
| Sleep command         | Put KAREN into standby                                | Implemented |
| Barge-in interruption | Interrupt KAREN while she is speaking                 | In progress |

*Feature status reflects the current development stage.*

## 🗣️ Voice Interaction

The current voice pipeline:

```text
          Microphone
               |
               v
        Wake Word Detection
          "Hey KAREN"
               |
               v
        Command Recording
               |
               v
        Faster-Whisper
       Speech-to-Text
               |
               v
          ChatService
               |
               v
         Ollama (LLM)
               |
               v
        Response Generation
               |
               v
           Piper TTS
               |
               v
            Speaker
```

### Example interaction

```text
You: Hey KAREN

KAREN: Yes boss. I'm listening.

You: Explain binary search.

KAREN: Binary search is an efficient searching
algorithm that works on sorted data...

You: Hey KAREN!

KAREN: Yes boss. I'm listening.
```
## 🏗️ Architecture

KAREN follows a modular architecture to keep individual responsibilities separated.

```text
KAREN-backend/
│
├── app/
│   ├── ai/
│   │   └── ollama_client.py
│   │
│   ├── db/
│   │   └── database.py
│   │
│   ├── repository/
│   │   └── conversation_repository.py
│   │
│   ├── services/
│   │   ├── chat_service.py
│   │   └── conversation_service.py
│   │
│   └── speech/
│       ├── micro_phone.py
│       ├── wake_word_detector.py
│       ├── whisper_client.py
│       ├── audio_processor.py
│       ├── tts_client.py
│       ├── voice_runtime.py
│       └── models/
│           └── piper/
│
├── tests/
│
├── run_karen.py
└── requirements.txt
```

*This is a simplified view of the current architecture, not an exhaustive file listing.*

## 🚀 Getting Started

### Prerequisites

- Python 3.11
- Ollama
- A locally available Ollama model
- A working microphone and speaker
- Git

### 1. Clone the repository

```bash
git clone https://github.com/xyraa04/Karen-backend.git

cd Karen-backend
```

### 2. Create a virtual environment

```bash
python3.11 -m venv .karen

source .karen/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start Ollama

```bash
ollama serve
```

In another terminal, download the model:

```bash
ollama pull llama3.2:3b
```

### 5. Start KAREN

```bash
python run_karen.py
```

Say:

```text
Hey KAREN
```

And start talking.

## 🧪 Testing

KAREN uses Pytest for testing individual components.

Run the test suite:

```bash
pytest -v
```

Run tests with additional output:

```bash
pytest -v -s
```

## 🗺️ Roadmap

KAREN is actively evolving. The following are planned development areas, not claims of existing functionality.

- [x] Local LLM integration with Ollama
- [x] Conversation persistence
- [x] Wake-word detection
- [x] Speech-to-text integration
- [x] Microphone buffering improvements
- [x] Piper text-to-speech integration
- [x] Basic voice interaction loop
- [x] Sleep / standby command
- [ ] Reliable voice interruption (barge-in)
- [ ] Improved acoustic echo handling
- [ ] Long-term conversational memory
- [ ] Context-aware assistant
- [ ] Desktop interface
- [ ] Tool execution and automation
- [ ] Robotics integration

## 🔒 Local-First Philosophy

KAREN is being designed around privacy and local execution.

The intention is to keep speech processing, language-model inference, and conversation storage on the user's machine wherever practical.

Some future integrations may require external services, but local-first operation remains a core design goal.

## 🤖 Future Vision

KAREN is not intended to remain just a terminal-based chatbot.

The bigger vision includes:

- A desktop AI companion.
- Persistent memory and personalized conversations.
- The ability to interact with applications and system tools.
- Voice-controlled workflows.
- Integration with ESP32-based robotics projects.
- A physical robotic companion powered by KAREN.

## 📌 Project Status

### ACTIVE DEVELOPMENT: 

KAREN is a personal experimental project. Features, architecture, and interfaces are subject to change as development continues.

## 👨‍💻 Author

** SUBHRO KOLAY **

GitHub: [@xyraa04](https://github.com/xyraa04)

Project: [KAREN Backend](https://github.com/xyraa04/Karen-backend)

---

\<p align="center">
&#x20; \<i>Built locally. Designed to listen. Made to think.\</i>
\</p>
