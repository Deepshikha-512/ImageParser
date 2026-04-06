# ImageUploader

Scaffolded from the PRD in `PRD.md`.

## What is included

- FastAPI backend
- SQLModel entity and repository for `parsed_images`
- OpenAI vision parser service
- Local filesystem storage for development
- React + TypeScript upload UI

## Backend setup

```powershell
cd c:\Users\deeps\OneDrive\Documents\PyCode\TESTPROJ\IMAGEUPLOADER\backend
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

## Frontend setup

```powershell
cd c:\Users\deeps\OneDrive\Documents\PyCode\TESTPROJ\IMAGEUPLOADER\frontend
npm install
npm run dev
```

## API endpoints

- `POST /api/images/upload` accepts multipart image uploads
- `POST /api/images/parse-file` accepts `{ "file_path": "..." }`
- `POST /api/images/parse-files` accepts `{ "file_paths": ["...", "..."] }`
- `GET /api/images` lists recent parsed images

## Notes

- The backend now uses `psycopg` v3, which is friendlier to newer Python versions than `psycopg2-binary`
- Use `localhost` in `DATABASE_URL` when the API connects to a local PostgreSQL instance; `0.0.0.0` is only for bind/listen addresses
- Set `LLM_PROVIDER=mock` in `.env` to test uploads without calling OpenAI
- Set `LLM_PROVIDER=openai` or `LLM_PROVIDER=gemini` and configure the matching provider key (`OPENAI_API_KEY` or `GEMINI_API_KEY`) when you want real vision parsing. When using Gemini 2.5 Flash, `GEMINI_MODEL` can target another vision-capable Gemini release if needed.
- Development file storage defaults to `C:/temp/testpath`
- PostgreSQL pooling is configurable through `DB_POOL_*` environment variables
- Parse methods are transaction-scoped in the service layer, so failures roll back cleanly
- Batch parsing uses a thread pool controlled by `PARSE_WORKERS`
- Production S3 support is intentionally left as the next extension point
- Set `OPENAI_API_KEY` before using the parsing endpoints
