# mind-archive-agent

`mind-archive-agent` is a production-style local AI memory workspace built with FastAPI and a lightweight single-page frontend. It ingests URLs or pasted text, extracts readable content, generates structured summaries, stores semantic memory, maintains a timeline, and exports archives to Markdown, PDF, and DOCX.

## Features

- URL ingestion with readable HTML extraction and lightweight chat detection
- Raw text ingestion with transcript normalization
- Structured summaries with `topics`, `insights`, `action_items`, and `compressed_conversation`
- Multi-provider routing for OpenAI, DeepSeek, and Kimi
- Local fallback summarization so the app is still runnable without API keys
- Semantic memory with Chroma persistence
- Timeline tracking with recent entries and recurring-topic trends
- Export support for Markdown, PDF, and Word
- Vanilla HTML/JS frontend

## Project Structure

```text
mind-archive-agent/
├── app/
├── config/
├── core/
├── data/
├── exporters/
├── ingestion/
├── memory/
├── ui/
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
└── run.sh
```

## Setup

1. Create and activate a virtual environment.

```powershell
cd E:\codex\mind-archive-agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies.

```powershell
pip install -r requirements.txt
```

3. Copy the environment template and add API keys if you want hosted model support.

```powershell
Copy-Item .env.example .env
```

4. Run the app.

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

5. Open [http://localhost:8000](http://localhost:8000).

## Environment Variables

- `OPENAI_API_KEY`
- `DEEPSEEK_API_KEY`
- `KIMI_API_KEY`
- `OPENAI_MODEL`
- `DEEPSEEK_MODEL`
- `KIMI_MODEL`
- `EMBEDDING_PROVIDER`
- `EMBEDDING_MODEL`

If no provider key is configured, the summarizer automatically falls back to a local rule-based summary flow.

## API Endpoints

- `POST /api/ingest/url`
- `POST /api/ingest/text`
- `POST /api/summarize`
- `POST /api/memory/search`
- `GET /api/memory/timeline`
- `POST /api/export`
- `GET /health`

## Local Data

- Raw payloads are stored in `data/raw/`
- Processed archives are stored in `data/processed/`
- Chroma memory data is stored in `data/memory/`

## Notes

- PDF export uses a Markdown-to-HTML-to-PDF pipeline.
- Chroma is configured as the default vector backend for local persistence.
- `data/` is ignored by git, so sample files are included only as starter examples in a fresh local workspace.
