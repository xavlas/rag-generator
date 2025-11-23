# 📖 Guide d'Installation - RAG Knowledge Base

## Prérequis

- Python 3.9+
- Node.js 16+
- pip et npm

## Installation Complète

### 1️⃣ Cloner/Accéder au dossier

```bash
cd /Users/xavier/Documents/github/rag-knowledge-base
```

### 2️⃣ Backend - Installation des dépendances

```bash
cd backend

# Créer un environnement virtuel
python3 -m venv venv

# Activer l'environnement (macOS/Linux)
source venv/bin/activate

# Ou sur Windows:
# venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt
```

### 3️⃣ Configuration (Optionnel - OpenAI)

```bash
# Copier le fichier d'exemple
cp .env.example .env

# Éditer .env et ajouter votre clé OpenAI si vous l'avez
# OPENAI_API_KEY=sk-...
```

**Si vous n'avez pas de clé OpenAI**: L'app fonctionnera quand même mais avec une réponse par défaut.

### 4️⃣ Frontend - Installation des dépendances

```bash
cd ../frontend
npm install
```

### 5️⃣ Lancer l'application

#### Option A: Scripts automatiques

**macOS/Linux:**
```bash
cd ..
chmod +x start.sh
./start.sh
```

**Windows:**
```bash
cd ..
start.bat
```

#### Option B: Lancer manuellement (2 terminaux)

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate
python -m uvicorn app.main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

## 🎉 Accès à l'application

Une fois lancée:

- **Application Web**: http://localhost:5173
- **Documentation API**: http://localhost:8000/docs
- **API Base**: http://localhost:8000

## 🔧 Première utilisation

1. Ouvrez http://localhost:5173 dans votre navigateur
2. Téléchargez un PDF via le formulaire
3. Écrivez une question
4. Cliquez sur "Ask Question"

## 📚 Structure du Backend

```
app/
├── main.py              # Endpoints FastAPI
├── rag_engine.py        # Logique RAG + Chroma
└── document_processor.py # Traitement PDF
```

## 🎨 Structure du Frontend

```
src/
├── components/
│   ├── DocumentPanel.vue  # Gestion des uploads
│   └── QueryPanel.vue     # Interface de requête
├── services/
│   └── api.js            # Appels API
├── stores/
│   └── rag.js            # État Pinia
├── App.vue               # Composant principal
└── main.js               # Point d'entrée
```

## 🐛 Problèmes courants

### Erreur "Module not found"
```bash
cd backend
pip install -r requirements.txt
```

### Port déjà en utilisation
Changez le port:
```bash
# Backend
python -m uvicorn app.main:app --reload --port 8001

# Frontend (dans vite.config.js)
```

### CORS errors
Le backend accepte tous les origins en dev. En production, modifiez dans `app/main.py`.

## 📄 Fichiers importants

- `backend/requirements.txt` - Dépendances Python
- `frontend/package.json` - Dépendances Node
- `backend/.env` - Configuration (clé OpenAI optionnelle)
- `README.md` - Documentation générale

## 🚀 Production

Pour déployer en production:

1. Définir `allow_origins` dans `app/main.py` au domaine réel
2. Générer la build frontend: `npm run build`
3. Servir la build avec un serveur web (Nginx, etc.)
4. Utiliser une base de données vectorielle persistante

---

**Questions?** Consultez le README.md principal ou les READMEs dans chaque dossier.
