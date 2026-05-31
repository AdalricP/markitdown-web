# MarkItDown Web

A Vercel-ready web interface for Microsoft MarkItDown.

## What it does

- Serves a static upload UI from `public/`.
- Converts uploaded files through a FastAPI endpoint at `/api/convert`.
- Uses MarkItDown's local-file conversion path only.
- Blocks remote URLs and arbitrary file paths.
- Limits uploads to 10 MB.

## Supported uploads

PDF, DOCX, PPTX, XLSX, XLS, HTML, text, CSV, JSON, XML, ZIP, EPUB, and Markdown.

## Local development

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload
```

Open `http://127.0.0.1:8000`.

## Deploying on Vercel

Connect the GitHub repository to Vercel. Vercel detects the FastAPI app from `app.py` and installs `requirements.txt`.

The app targets Python 3.12 via `.python-version`.
