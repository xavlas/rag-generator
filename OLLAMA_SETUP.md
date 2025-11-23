# Configuration RAG avec Ollama

## 🎯 Objectif
Ce guide explique comment configurer votre application RAG pour utiliser **Ollama** comme backend LLM local, plutôt que de dépendre d'une clé API OpenAI externe.

## 📋 Prérequis

- **Ollama** installé et démarré sur votre machine
- **Python 3.10+** et **Node.js 16+** pour l'application
- Port **11434** disponible (Ollama)
- Ports **8000** (Backend) et **5173** (Frontend) disponibles

## 🚀 Installation d'Ollama

### Sur macOS
1. Visitez [ollama.ai](https://ollama.ai)
2. Téléchargez l'installateur macOS
3. Installez normalement
4. Lancez Ollama depuis Applications

### Vérification de l'installation
```bash
# Vérifiez que Ollama est en écoute
curl http://localhost:11434/api/tags

# Réponse attendue:
{"models":[...]}
```

## 📦 Configuration du modèle

### Étape 1: Télécharger un modèle
```bash
# Pour les meilleures performances (7B, bonne qualité)
ollama pull mistral

# Autres options populaires:
ollama pull llama2          # Modèle de référence (7B)
ollama pull neural-chat     # Optimisé pour le chat (7B)
ollama pull dolphin-mixtral # Plus puissant (Mixtral 8x7B)
```

### Étape 2: Tester le modèle
```bash
ollama run mistral
# Tapez une question pour tester
# Quittez avec Ctrl+D
```

## ⚙️ Configuration de l'application

### 1. Fichier `.env` backend
Créez ou modifiez `/backend/.env`:

```properties
# ===== LLM Configuration =====
# Ollama (recommandé pour développement local)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=mistral

# OpenAI (optionnel, fallback)
# OPENAI_API_KEY=sk-... (laisser vide si vous utilisez uniquement Ollama)

# ===== Database Configuration =====
RAG_DB_PATH=./rag_db
```

### 2. Vérification des imports
L'application charge automatiquement le `LLMProvider` qui:
1. **Essaie Ollama en premier** (http://localhost:11434)
2. **Utilise OpenAI en fallback** si Ollama n'est pas disponible
3. **Mode fallback** si aucun n'est disponible

## 🏃 Démarrage de l'application

### Option 1: Script automatique (recommandé)
```bash
cd /Users/xavier/Documents/github/rag-knowledge-base
bash start.sh
```

### Option 2: Manuel

**Terminal 1 - Backend:**
```bash
cd /Users/xavier/Documents/github/rag-knowledge-base
source backend/venv/bin/activate
cd backend
python -m uvicorn app.main:app --port 8000 --reload
```

**Terminal 2 - Frontend:**
```bash
cd /Users/xavier/Documents/github/rag-knowledge-base/frontend
npm run dev
```

## 🧪 Test d'intégration

### Test de la connexion Ollama
```bash
# Vérifiez que Ollama est accessible
curl http://localhost:11434/api/tags

# Testez la génération
curl -X POST http://localhost:11434/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "model": "mistral",
    "prompt": "Bonjour",
    "stream": false
  }'
```

### Test de l'API RAG
```bash
# Santé de l'application
curl http://localhost:8000/health

# Stats du RAG
curl http://localhost:8000/api/stats

# Devrait afficher: "llm_provider": "OllamaProvider" (ou OpenAIProvider si Ollama n'est pas dispo)
```

## 📊 Indicateurs de succès

### Logs attendus au démarrage du backend:
```
Initializing RAG Engine...
✓ Loaded embeddings model: all-MiniLM-L6-v2
✅ Using Ollama (mistral)
✓ LLM provider initialized. Using: OllamaProvider
✓ Loaded 0 documents from storage
✓ RAG Engine initialized. Documents in DB: 0
```

### Si OpenAI est utilisé à la place:
```
✅ Using OpenAI (gpt-3.5-turbo)
```

### Si aucun n'est disponible:
```
⚠️  No LLM provider available. Will use fallback mode.
```

## 🔧 Troubleshooting

### Ollama non accessible
```bash
# Vérifiez que le service est démarré
ps aux | grep ollama

# Redémarrez Ollama:
# - Quittez l'application Ollama
# - Relancez-la depuis Applications

# Vérifiez le port:
lsof -i :11434
```

### Modèle non trouvé
```bash
# Listez les modèles disponibles
ollama list

# Si vide, téléchargez:
ollama pull mistral
```

### Lenteur du système
- **Modèles recommandés pour CPU**: mistral (7B), neural-chat (7B)
- **Modèles recommandés pour GPU** (VRAM 8GB+): dolphin-mixtral
- Réduisez `max_tokens` dans `llm_provider.py` si trop lent

### Erreur "Connection refused"
1. Vérifiez que Ollama est en cours d'exécution: `ollama list`
2. Vérifiez l'URL: doit être `http://localhost:11434`
3. Pas de proxy/firewall bloquant localhost

## 📚 Structure du système

```
backend/
├── app/
│   ├── main.py              # API FastAPI
│   ├── rag_engine.py        # Moteur RAG
│   ├── llm_provider.py      # ✨ Abstraction LLM (Ollama/OpenAI)
│   ├── document_processor.py # Traitement PDF/TXT
│   └── ...
├── .env                     # Variables de config
├── requirements.txt         # Dépendances Python
└── venv/                    # Environnement virtuel

frontend/
├── src/
│   ├── App.vue
│   ├── components/
│   ├── stores/
│   └── services/
├── package.json
└── ...
```

## 🎨 Architecture du LLMProvider

```python
LLMProvider (Orchestrator)
├── OllamaProvider (Prioritaire)
│   └── http://localhost:11434/api/generate
├── OpenAIProvider (Fallback)
│   └── OpenAI API avec clé OPENAI_API_KEY
└── Fallback Mode (Dernier recours)
    └── Simple texte basé sur les sources
```

**Logique de sélection:**
1. ✅ Vérifie si Ollama est accessible
2. ❌ Si non, vérifie la clé OpenAI
3. ❌ Si aucun, utilise le mode fallback

## 🌐 URLs et endpoints

| Composant | URL | Statut |
|-----------|-----|--------|
| Frontend | http://localhost:5173 | ✅ Démarrage en dev |
| Backend API | http://localhost:8000 | ✅ FastAPI |
| API Docs | http://localhost:8000/docs | ✅ Swagger UI |
| Ollama API | http://localhost:11434 | ✅ Service LLM |

## 📝 Variables d'environnement

| Variable | Default | Description |
|----------|---------|-------------|
| OLLAMA_BASE_URL | http://localhost:11434 | URL du service Ollama |
| OLLAMA_MODEL | mistral | Modèle Ollama à utiliser |
| OPENAI_API_KEY | (vide) | Clé OpenAI pour fallback |
| OPENAI_MODEL | gpt-3.5-turbo | Modèle OpenAI pour fallback |
| RAG_DB_PATH | ./rag_db | Chemin de la base vectorielle |

## 💡 Conseils d'utilisation

1. **Pour la meilleure expérience**: Utilisez Ollama en local. C'est gratuit, privé et rapide.
2. **Pas besoin de clé OpenAI**: Laissez `OPENAI_API_KEY` vide si vous n'en avez pas besoin.
3. **Performance**: Le premier appel après démarrage peut être lent (chargement du modèle). Les suivants sont plus rapides.
4. **Modèle optimal**: "mistral" offre un bon équilibre qualité/vitesse pour un usage courant.

## 🎓 Ressources supplémentaires

- [Ollama Documentation](https://github.com/ollama/ollama)
- [Modèles disponibles](https://ollama.ai/library)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Vue.js 3](https://vuejs.org/)

## 📞 Support

Pour les problèmes:
1. Vérifiez les logs du backend: `stdout` du terminal
2. Testez Ollama directement: `curl http://localhost:11434/api/tags`
3. Vérifiez le fichier `.env` dans `backend/`
4. Consultez la section Troubleshooting ci-dessus

---
**Dernière mise à jour:** 2025-11-22
**Statut:** ✅ Ollama complètement intégré et testé
