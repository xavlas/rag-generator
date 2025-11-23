#!/usr/bin/env python3
"""
RAG Knowledge Base - API Client Example
Exemple d'utilisation de l'API
"""

import requests
import json
from pathlib import Path

BASE_URL = "http://localhost:8000/api"

def health_check():
    """Vérifie si l'API est disponible"""
    try:
        response = requests.get(f"{BASE_URL.rsplit('/api', 1)[0]}/health")
        print(f"✅ API Health: {response.json()}")
        return True
    except:
        print("❌ API not accessible. Make sure the backend is running on port 8000")
        return False

def upload_document(pdf_path):
    """Upload un document PDF"""
    print(f"\n📤 Uploading: {pdf_path}")
    
    with open(pdf_path, 'rb') as f:
        files = {'file': f}
        response = requests.post(f"{BASE_URL}/documents/upload", files=files)
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Success!")
        print(f"   Document ID: {data['document_id']}")
        print(f"   Filename: {data['filename']}")
        print(f"   Chunks created: {data['chunks_created']}")
        return data['document_id']
    else:
        print(f"❌ Error: {response.json()}")
        return None

def list_documents():
    """Liste tous les documents"""
    print("\n📄 Listing documents...")
    
    response = requests.get(f"{BASE_URL}/documents/list")
    data = response.json()
    
    documents = data['documents']
    if not documents:
        print("   No documents uploaded yet")
    else:
        for doc in documents:
            print(f"   - {doc['filename']} ({doc['chunk_count']} chunks)")
    
    return documents

def query_rag(query, top_k=3):
    """Interroge la base de connaissances"""
    print(f"\n🔍 Query: {query}")
    print(f"   Top K: {top_k}")
    
    response = requests.post(
        f"{BASE_URL}/query",
        json={"query": query, "top_k": top_k}
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n💡 Answer:")
        print(f"   {data['answer']}")
        
        if data['sources']:
            print(f"\n📎 Sources ({len(data['sources'])}):")
            for i, source in enumerate(data['sources'], 1):
                print(f"   {i}. {source['filename']} (Relevance: {source['relevance']*100:.0f}%)")
                print(f"      {source['excerpt']}")
        
        return data
    else:
        print(f"❌ Error: {response.json()}")
        return None

def get_stats():
    """Affiche les statistiques"""
    print("\n📊 Knowledge Base Stats:")
    
    response = requests.get(f"{BASE_URL}/stats")
    data = response.json()
    
    print(f"   Total Documents: {data['total_documents']}")
    print(f"   Total Chunks: {data['total_chunks']}")
    
    return data

def delete_document(doc_id):
    """Supprime un document"""
    print(f"\n🗑️  Deleting document: {doc_id}")
    
    response = requests.delete(f"{BASE_URL}/documents/{doc_id}")
    
    if response.status_code == 200:
        print("✅ Document deleted successfully")
    else:
        print(f"❌ Error: {response.json()}")

def main():
    """Exemple d'utilisation complet"""
    print("="*50)
    print("RAG Knowledge Base - API Example")
    print("="*50)
    
    # Vérifier que l'API fonctionne
    if not health_check():
        return
    
    # Lister les documents actuels
    docs = list_documents()
    
    # Si pas de documents, on peut en ajouter
    # Décommentez pour tester avec un vrai PDF
    # doc_id = upload_document("./example.pdf")
    
    if docs:
        # Faire une requête
        print("\n" + "="*50)
        print("Testing Query...")
        print("="*50)
        
        query_rag("What is this document about?", top_k=3)
        
        # Afficher les stats
        print("\n" + "="*50)
        get_stats()
    
    print("\n" + "="*50)
    print("✅ All tests completed!")
    print("="*50)

if __name__ == "__main__":
    main()
