# Backend (FastAPI)

This is a FastAPI backend for AI Avatar. It exposes REST/WebSocket endpoints consumed by the Next.js frontend.

## Local development

1. Create a virtual environment and install dependencies:
   - Windows PowerShell
   - python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt

2. Start the server:
   - python start_server.py

The API will be available at http://127.0.0.1:8001.

## Production

Deploy this backend to a server or platform of your choice (Render, Railway, Fly.io, EC2, etc.). Expose a public base URL and configure `NEXT_PUBLIC_API_URL` in Vercel to point to it.

For a simple uvicorn run:

python -m uvicorn main:app --host 0.0.0.0 --port 8001 --workers 2

Ensure environment variables required by `gemini_service.py` (e.g., Google API key) are set in your deployment environment.
