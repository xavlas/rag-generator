# RAG Knowledge Base - Application Complète avec Ollama

Application complète de Retrieval-Augmented Generation (RAG) pour créer une base de connaissances à partir de documents PDF/TXT et interroger celle-ci avec des réponses générées par **Ollama local**.

## ✨ Nouveauté: Intégration Ollama complète

Cette application utilise maintenant **Ollama comme LLM principal** pour générer les réponses:
- 🎯 **Ollama** (local, gratuit, privé) - **Principal**
- 🔄 **OpenAI** (fallback optionnel avec API key)
- 📄 **Mode texte** (dernier recours)

**Zéro configuration requise** - Le système auto-détecte Ollama!

## 🚀 Démarrage rapide (30 secondes)

### 1. Ollama (dans un terminal)
```bash
ollama serve
```

### 2. Application
```bash
cd /Users/xavier/Documents/github/rag-knowledge-base
bash start.sh
```

### 3. Utilisez!
- Interface: http://localhost:5173
- API: http://localhost:8000/docs

## 📋 Vue d'ensemble

Cette application permet de:
- **Upload** de documents (PDF ou TXT)
- **Indexation** automatique avec embeddings (SentenceTransformers)
- **Stockage vectoriel** local (JSON/NumPy)
- **Interrogation** intelligente de votre base
- **Réponses IA** générées par **Ollama local**
- **Retrieval** des sources pertinentes avec scores

## 📁 Structure du projet

```
rag-knowledge-base/
├── backend/
│   ├── app/
│   │   ├── main.py              # API FastAPI
│   │   ├── rag_engine.py        # Moteur RAG + embeddings
│   │   ├── llm_provider.py      # ✨ Ollama/OpenAI orchestration
│   │   ├── document_processor.py # Traitement PDF/TXT
│   │   └── __init__.py
│   ├── requirements.txt          # torch, fastapi, sentence-transformers...
│   ├── .env                      # Configuration Ollama
│   ├── venv/                     # Environnement Python
│   └── README.md
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   ├── stores/
│   │   ├── App.vue
│   │   ├── style.css             # ✨ Tailwind CSS base
│   │   └── main.ts
│   ├── postcss.config.cjs        # ✨ ESM format
│   ├── tailwind.config.cjs       # ✨ ESM format
│   ├── vite.config.ts
│   └── package.json
├── rag_db/                       # 📚 Base vectorielle (créée auto)
│   ├── embeddings.npy
│   ├── documents.json
│   └── metadata.json
├── OLLAMA_SETUP.md               # 📚 Guide Ollama complet
├── QUICKSTART.md                 # 🚀 30 secondes pour démarrer
├── diagnose.sh                   # 🔍 Diagnostic système
├── COMPLETION_REPORT.md          # 📋 Rapport de réalisation
├── INTEGRATION_SUMMARY.md        # ✨ Résumé intégration
├── start.sh                      # ▶️ Script démarrage automatique
└── README.md
│   │   └── main.js
│   ├── package.json
│   ├── vite.config.js
│   └── README.md
└── documents/                    # Dossier pour les PDFs
```

## 🚀 Démarrage rapide

### 1. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # macOS/Linux
# ou: venv\Scripts\activate (Windows)
pip install -r requirements.txt

# Configuration (optionnel)
cp .env.example .env
# Éditez .env si vous avez une clé OpenAI

python -m uvicorn app.main:app --reload --port 8000
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

L'application sera disponible sur `http://localhost:5173`

## 🔧 Configuration

### OpenAI (Optionnel)

Si vous avez une clé OpenAI, elle sera utilisée pour générer les réponses. Sinon, l'app utilisera une réponse par défaut.

```bash
# Dans backend/.env
OPENAI_API_KEY=sk-...
LLM_MODEL=gpt-3.5-turbo
```

### Ollama (Local, sans clé API)

Installez [Ollama](https://ollama.ai) et lancez un modèle:

```bash
ollama pull mistral
ollama serve
```

Puis configurez dans `.env`:
```
LLM_MODEL=ollama
```

## 📚 Utilisation

1. **Upload un PDF**
   - Accédez à l'interface web
   - Drag & drop ou cliquez pour sélectionner des fichiers PDF

2. **Interrogez votre base**
   - Écrivez votre question
   - Sélectionnez le nombre de résultats
   - Cliquez sur "Ask Question"

3. **Visualisez les réponses**
   - La réponse générée par l'IA
   - Les sources pertinentes avec scores

## 🛠️ Technologies

**Backend:**
- FastAPI
- Chroma DB (stockage vectoriel)
- LangChain
- PyPDF2
- Sentence Transformers (embeddings locaux)

**Frontend:**
- Vue 3
- Vite
- Tailwind CSS
- Pinia (state management)
- Axios

## 📖 API Documentation

Accédez à la documentation interactive Swagger:
```
http://localhost:8000/docs
```

## 🔍 Endpoints Principaux

```
POST   /api/documents/upload        Upload un PDF
GET    /api/documents/list          Liste des documents
DELETE /api/documents/{doc_id}      Supprime un document
POST   /api/query                   Interroge la base
GET    /api/stats                   Stats de la base
```

## 🐛 Troubleshooting

### Erreur "ModuleNotFoundError"
```bash
cd backend
pip install -r requirements.txt
```

### Erreur CORS
L'API accepte toutes les origins en dev. En production, modifiez `app/main.py`

### Pas de réponses pertinentes
- Vérifiez que les PDFs contiennent du texte exploitable
- Augmentez `top_k` pour plus de contexte
- Améliorez vos questions

## 📄 Licences

MIT

---

**Besoin d'aide?** Consultez les READMEs dans les dossiers `backend/` et `frontend/`
