# RAG Knowledge Base - Configuration de Production

## Variables d'Environnement

```bash
# LLM Configuration
OPENAI_API_KEY=sk-your-key-here
LLM_MODEL=gpt-3.5-turbo

# Database
CHROMA_DB_PATH=/var/lib/rag/chroma_db

# API
API_HOST=0.0.0.0
API_PORT=8000

# CORS
CORS_ORIGINS=https://yourdomain.com,https://app.yourdomain.com

# Security
SECRET_KEY=your-secret-key-here
```

## Déploiement avec Docker

### Build les images
```bash
docker-compose build
```

### Lancer les conteneurs
```bash
docker-compose up -d
```

### Logs
```bash
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Stop
```bash
docker-compose down
```

## Déploiement Manuel

### Backend - Supervisor/Systemd

Créer `/etc/systemd/system/rag-backend.service`:
```ini
[Unit]
Description=RAG Knowledge Base Backend
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/rag-knowledge-base/backend
Environment="PATH=/opt/rag-knowledge-base/backend/venv/bin"
ExecStart=/opt/rag-knowledge-base/backend/venv/bin/gunicorn -w 4 -b 0.0.0.0:8000 app.main:app
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

### Frontend - Nginx

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://localhost:5173;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## Optimisations

### Chroma DB
- Utilisez une base de données persistante externe (PostgreSQL + Chroma)
- Activez le cache si nécessaire

### API FastAPI
```bash
# Utiliser gunicorn avec plusieurs workers
gunicorn -w 4 -b 0.0.0.0:8000 app.main:app

# Ou uvicorn
uvicorn app.main:app --workers 4 --host 0.0.0.0 --port 8000
```

### Frontend
- Générer la build: `npm run build`
- Servir les fichiers statiques avec un CDN
- Activer la compression gzip

## Monitoring

- Configurer les logs
- Utiliser Prometheus/Grafana pour les métriques
- Monitorer l'usage du disque (Chroma DB peut devenir volumineux)
- Configurer des alertes

## Backup

```bash
# Backup Chroma DB
tar -czf chroma_db_backup.tar.gz chroma_db/

# Backup des PDFs
tar -czf documents_backup.tar.gz documents/
```

## Sécurité

1. ✅ HTTPS obligatoire
2. ✅ Ajouter authentication (JWT tokens)
3. ✅ Rate limiting sur les endpoints
4. ✅ Validation stricte des uploads
5. ✅ Isoler les clés API
6. ✅ CORS restrictif (liste blanche)

## Troubleshooting Production

### Logs
```bash
# Backend
tail -f /var/log/rag-backend.log

# Nginx
tail -f /var/log/nginx/error.log
```

### Memory leaks
- Monitorer l'usage mémoire de Chroma
- Redémarrer régulièrement si nécessaire
- Implémenter un garbage collection

### Performance
- Augmenter le nombre de workers
- Utiliser un cache Redis pour les requêtes fréquentes
- Optimiser la taille des chunks

---

Pour plus d'informations, consultez la documentation principale.
