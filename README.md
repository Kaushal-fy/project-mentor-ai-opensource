# Project Mentor AI - Open-Source Version

Lightweight multi-agent educational application scaffold integrating local AI models,
Chroma memory, and a Streamlit frontend. Fully open-source with no cloud dependencies.

## Features

- **Intelligent Routing**: Automatically routes queries to specialized agents (Math, CS, Language, etc.) based on keywords and toggles.
- **Local AI**: Uses open-source LLMs (e.g., GPT-2, DialoGPT) via Hugging Face Transformers for knowledge base responses.
- **Memory**: Stores and retrieves conversational memory using Chroma vector database.
- **Translations**: Real-time language translation using Google Translate API.
- **No Cloud Dependencies**: Fully open-source, no AWS, Bedrock, or proprietary services required.

## Setup (local development):

1. Create a Python 3.10+ venv and activate it.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run Streamlit:

```bash
streamlit run app/app.py --server.port=8501 --server.headless=true --server.address=0.0.0.0
```

## Usage

- **Active Agent Selection**:
  - `teacher`: Intelligent routing with toggles.
  - `kb`: Direct local LLM queries.
  - `memory`: Direct memory retrieval/storage.

- **Toggles**: Enable/disable agents for routing (Math, CS, Language, etc.).

- **Local Model Selection**: Choose from available models (e.g., gpt2, microsoft/DialoGPT-medium).

## Notes

- This scaffold includes placeholders for Strands `@tool` decorator. If the
  `strands-agents` package isn't available, the code uses a no-op decorator
  so the project remains importable for development.
- GPU recommended for better LLM performance.
- Memory is stored locally in `./chroma_db`.

## Differences from AWS Version

- **No AWS Services**: Replaced Bedrock with local Transformers, OpenSearch with Chroma.
- **Open-Source**: All dependencies are free and open-source.
- **Local Execution**: Runs entirely on your machine.
