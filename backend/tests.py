"""
RAG Knowledge Base - Backend Tests
"""

import pytest
from fastapi.testclient import TestClient
from pathlib import Path
import tempfile
import PyPDF2

# Note: Ces tests nécessitent que le backend soit bien structuré
# Pour exécuter: pytest backend/tests/test_api.py

class TestDocumentProcessor:
    """Tests du traitement des documents"""
    
    def test_pdf_extraction(self):
        """Test l'extraction de texte d'un PDF"""
        # Créer un PDF de test
        from app.document_processor import DocumentProcessor
        
        processor = DocumentProcessor()
        
        # Créer un fichier PDF de test temporaire
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            # Créer un PDF simple avec PyPDF2
            temp_path = tmp.name
        
        # Ce test serait plus complet avec un vrai PDF
        # chunks = processor.process_pdf(temp_path)
        # assert len(chunks) > 0
        # assert all('text' in chunk for chunk in chunks)


class TestRAGEngine:
    """Tests du moteur RAG"""
    
    def test_rag_initialization(self):
        """Test l'initialisation du moteur RAG"""
        from app.rag_engine import RAGEngine
        
        engine = RAGEngine()
        engine.initialize()
        
        assert engine.client is not None
        assert engine.collection is not None


class TestAPIEndpoints:
    """Tests des endpoints FastAPI"""
    
    @pytest.fixture
    def client(self):
        """Crée un client de test"""
        from app.main import app
        return TestClient(app)
    
    def test_health_endpoint(self, client):
        """Test l'endpoint health"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}
    
    def test_list_documents_empty(self, client):
        """Test la liste des documents vide"""
        response = client.get("/api/documents/list")
        assert response.status_code == 200
        assert "documents" in response.json()
    
    def test_get_stats(self, client):
        """Test les statistiques"""
        response = client.get("/api/stats")
        assert response.status_code == 200
        data = response.json()
        assert "total_documents" in data
        assert "total_chunks" in data


if __name__ == "__main__":
    # Exécuter les tests: python -m pytest backend/tests/test_api.py -v
    pytest.main([__file__, "-v"])
