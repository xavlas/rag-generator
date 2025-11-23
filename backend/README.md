# RAG Knowledge Base - Backend

API FastAPI pour gérer votre base de connaissances RAG.

## Installation

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Configuration

1. Copiez `.env.example` en `.env`
2. Configurez votre clé OpenAI API (optionnel si vous utilisez Ollama)

```bash
cp .env.example .env
```

## Démarrage

```bash
python -m uvicorn app.main:app --reload --port 8000
```

L'API sera disponible sur `http://localhost:8000`

### Documentation API

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Endpoints

- `POST /api/documents/upload` - Upload un PDF
- `GET /api/documents/list` - Liste les documents
- `DELETE /api/documents/{doc_id}` - Supprime un document
- `POST /api/query` - Interroge la base de connaissances
- `GET /api/stats` - Statistiques de la base

## Architecture

- `document_processor.py` - Traitement des PDFs
- `rag_engine.py` - Moteur RAG avec Chroma
- `main.py` - API FastAPI
