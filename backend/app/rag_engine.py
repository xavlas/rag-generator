"""
RAG Engine with custom vector storage and LLM provider support
"""
import os
import json
import pickle
import numpy as np
from typing import List, Tuple, Dict
from dotenv import load_dotenv
import uuid
from sentence_transformers import SentenceTransformer
from .llm_provider import LLMProvider

load_dotenv()


class RAGEngine:
    def __init__(self, persist_directory: str = "./rag_db"):
        """
        Initialize RAG Engine with custom vector storage and Ollama/OpenAI support
        
        Args:
            persist_directory: Directory for storing embeddings and documents
        """
        self.persist_directory = persist_directory
        self.embeddings_model = None
        self.documents = []  # Store document chunks with metadata
        self.embeddings = []  # Store embeddings as numpy array
        self.documents_metadata = {}  # Store document metadata
        self.llm_provider = None
        self.embedding_model_name = "all-MiniLM-L6-v2"
        
        # Set up model cache directory
        self.model_cache_dir = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), 
            "model_cache"
        )
        
        # Create persist directory if not exists
        os.makedirs(persist_directory, exist_ok=True)
        os.makedirs(self.model_cache_dir, exist_ok=True)
        
    def initialize(self):
        """Initialize embeddings model and LLM provider"""
        try:
            print("Initializing RAG Engine...")
            
            # Initialize embeddings model with local cache
            print(f"Loading model from cache: {self.model_cache_dir}")
            try:
                self.embeddings_model = SentenceTransformer(
                    self.embedding_model_name,
                    cache_folder=self.model_cache_dir
                )
                print(f"✓ Loaded embeddings model: {self.embedding_model_name}")
            except Exception as model_error:
                print(f"⚠ Error loading model from cache: {str(model_error)}")
                print("Attempting to download model (this may take a few minutes)...")
                
                # Try without cache folder specification
                try:
                    self.embeddings_model = SentenceTransformer(self.embedding_model_name)
                    print(f"✓ Loaded embeddings model: {self.embedding_model_name}")
                except Exception as download_error:
                    raise Exception(
                        f"Failed to load embedding model. "
                        f"Please check your internet connection and try running: "
                        f"'python backend/download_model.py' to pre-download the model. "
                        f"Error: {str(download_error)}"
                    )
            
            # Initialize LLM provider (tries Ollama first, falls back to OpenAI)
            self.llm_provider = LLMProvider()
            print(f"✓ LLM provider initialized. Using: {self.llm_provider.provider.__class__.__name__}")
            
            # Load persisted data if exists
            self._load_persisted_data()
            print(f"✓ RAG Engine initialized. Documents in DB: {len(self.documents_metadata)}")
            
        except Exception as e:
            raise Exception(f"Error initializing RAG Engine: {str(e)}")
    
    def add_documents(self, chunks: List[dict], filename: str) -> str:
        """
        Add documents to the knowledge base
        
        Args:
            chunks: List of document chunks
            filename: Name of the document
            
        Returns:
            Document ID
        """
        try:
            doc_id = str(uuid.uuid4())
            
            # Generate embeddings for all chunks
            texts = [chunk["text"] for chunk in chunks]
            embeddings = self.embeddings_model.encode(texts, convert_to_numpy=True)
            
            # Store documents with metadata
            for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                chunk_id = f"{doc_id}_{i}"
                self.documents.append({
                    "id": chunk_id,
                    "doc_id": doc_id,
                    "text": chunk["text"],
                    "filename": filename,
                    "chunk_index": chunk["chunk_index"],
                    "source": chunk.get("source", filename)
                })
                self.embeddings.append(embedding)
            
            # Store document metadata
            self.documents_metadata[doc_id] = {
                "filename": filename,
                "chunk_count": len(chunks),
                "created_at": __import__("datetime").datetime.now().isoformat()
            }
            
            # Persist to disk
            self._save_persisted_data()
            
            print(f"✓ Added {len(chunks)} chunks from {filename} (doc_id: {doc_id})")
            return doc_id
        
        except Exception as e:
            raise Exception(f"Error adding documents: {str(e)}")
    
    def query(self, query_text: str, top_k: int = 3) -> Tuple[str, List[dict]]:
        """
        Query the knowledge base and generate answer using Ollama or OpenAI
        
        Args:
            query_text: User query
            top_k: Number of top results to retrieve
            
        Returns:
            Tuple of (answer, sources)
        """
        try:
            if not self.documents:
                return "No documents in the knowledge base yet. Please upload some documents first.", []
            
            # Generate embedding for query
            query_embedding = self.embeddings_model.encode(query_text, convert_to_numpy=True)
            
            # Calculate cosine similarity
            embeddings_array = np.array(self.embeddings)
            similarities = np.dot(embeddings_array, query_embedding) / (
                np.linalg.norm(embeddings_array, axis=1) * np.linalg.norm(query_embedding) + 1e-10
            )
            
            # Get top-k results
            top_indices = np.argsort(similarities)[::-1][:top_k]
            
            # Extract documents and metadata
            sources = []
            context_docs = []
            for idx in top_indices:
                doc = self.documents[idx]
                similarity = similarities[idx]
                
                sources.append({
                    "filename": doc["filename"],
                    "chunk_index": doc["chunk_index"],
                    "relevance": float(similarity),
                    "excerpt": doc["text"][:200] + "..." if len(doc["text"]) > 200 else doc["text"]
                })
                context_docs.append(doc["text"])
            
            # Generate answer using LLM provider
            answer = self._generate_answer(query_text, context_docs)
            
            return answer, sources
        
        except Exception as e:
            raise Exception(f"Error querying RAG: {str(e)}")
    
    def _generate_answer(self, query: str, context_docs: List[str]) -> str:
        """
        Generate answer using LLM provider (Ollama or OpenAI)
        
        Args:
            query: User query
            context_docs: Retrieved relevant documents
            
        Returns:
            Generated answer
        """
        try:
            if not self.llm_provider or not self.llm_provider.provider:
                return self._fallback_answer(query, context_docs)
            
            context = "\n\n".join(context_docs)
            
            prompt = f"""Based on the following context from knowledge documents, answer the user's question concisely.

Context:
{context}

Question: {query}

Answer (be concise and helpful):"""
            
            # Use the LLM provider (will use Ollama or OpenAI)
            answer = self.llm_provider.generate(prompt)
            return answer
        
        except Exception as e:
            print(f"Error generating answer with LLM: {str(e)}")
            return self._fallback_answer(query, context_docs)
    
    def _fallback_answer(self, query: str, context_docs: List[str]) -> str:
        """
        Fallback answer generation without LLM
        
        Args:
            query: User query
            context_docs: Retrieved documents
            
        Returns:
            Simple answer based on context
        """
        answer = f"Based on the knowledge base, here are relevant passages:\n\n"
        for i, doc in enumerate(context_docs, 1):
            answer += f"{i}. {doc[:300]}...\n\n"
        return answer
    
    def list_documents(self) -> List[dict]:
        """List all documents in the knowledge base"""
        return [
            {**meta, "doc_id": doc_id}
            for doc_id, meta in self.documents_metadata.items()
        ]
    
    def delete_document(self, doc_id: str):
        """Delete a document from the knowledge base"""
        try:
            # Find all chunks for this document
            indices_to_delete = [
                i for i, doc in enumerate(self.documents)
                if doc["doc_id"] == doc_id
            ]
            
            # Delete in reverse order to maintain indices
            for idx in sorted(indices_to_delete, reverse=True):
                del self.documents[idx]
                del self.embeddings[idx]
            
            # Remove from metadata
            if doc_id in self.documents_metadata:
                del self.documents_metadata[doc_id]
            
            # Persist changes
            self._save_persisted_data()
            
            print(f"✓ Deleted document {doc_id}")
        
        except Exception as e:
            raise Exception(f"Error deleting document: {str(e)}")
    
    def clear_all_documents(self):
        """Clear all documents from the knowledge base"""
        try:
            self.documents = []
            self.embeddings = []
            self.documents_metadata = {}
            self._save_persisted_data()
            print("✓ Cleared all documents")
        except Exception as e:
            raise Exception(f"Error clearing documents: {str(e)}")
    
    def reload_all_documents(self, doc_processor, uploaded_files_dir: str):
        """Reload all documents with new chunk settings"""
        try:
            # Get list of original files stored
            if not os.path.exists(uploaded_files_dir):
                raise Exception("No uploaded files found to reload")
            
            files = [f for f in os.listdir(uploaded_files_dir) 
                    if f.endswith('.pdf') or f.endswith('.txt')]
            
            if not files:
                raise Exception("No documents to reload")
            
            # Clear existing documents
            self.clear_all_documents()
            
            # Reload each file
            reloaded_count = 0
            for filename in files:
                file_path = os.path.join(uploaded_files_dir, filename)
                
                # Process based on file type
                if filename.endswith('.pdf'):
                    chunks = doc_processor.process_pdf(file_path)
                else:
                    chunks = doc_processor.process_text(file_path)
                
                # Add to RAG engine
                self.add_documents(chunks, filename)
                reloaded_count += 1
                print(f"✓ Reloaded: {filename}")
            
            return reloaded_count
            
        except Exception as e:
            raise Exception(f"Error reloading documents: {str(e)}")
    
    def get_stats(self) -> dict:
        """Get statistics about the knowledge base"""
        try:
            # Calculate database size
            db_size = 0
            db_path = self.persist_directory
            if os.path.exists(db_path) and os.path.isdir(db_path):
                for filename in os.listdir(db_path):
                    filepath = os.path.join(db_path, filename)
                    if os.path.isfile(filepath):
                        db_size += os.path.getsize(filepath)
            
            # Convert to human-readable format
            if db_size < 1024:
                db_size_str = f"{db_size} B"
            elif db_size < 1024 * 1024:
                db_size_str = f"{db_size / 1024:.1f} KB"
            else:
                db_size_str = f"{db_size / (1024 * 1024):.1f} MB"
            
            # Get documents list
            docs_list = self.list_documents()
            
            return {
                "total_documents": len(self.documents_metadata),
                "total_chunks": len(self.documents),
                "database_size": db_size_str,
                "database_size_bytes": db_size,
                "llm_provider": self.llm_provider.provider.__class__.__name__ if self.llm_provider and self.llm_provider.provider else "Not initialized",
                "documents": docs_list
            }
        
        except Exception as e:
            print(f"❌ Error in get_stats: {str(e)}")
            import traceback
            traceback.print_exc()
            raise Exception(f"Error getting stats: {str(e)}")
    
    def _save_persisted_data(self):
        """Save embeddings and documents to disk"""
        try:
            # Save embeddings as numpy file
            embeddings_path = os.path.join(self.persist_directory, "embeddings.npy")
            embeddings_array = np.array(self.embeddings) if self.embeddings else np.array([])
            np.save(embeddings_path, embeddings_array)
            
            # Save documents as JSON
            documents_path = os.path.join(self.persist_directory, "documents.json")
            with open(documents_path, "w") as f:
                json.dump(self.documents, f, indent=2)
            
            # Save metadata as JSON
            metadata_path = os.path.join(self.persist_directory, "metadata.json")
            with open(metadata_path, "w") as f:
                json.dump(self.documents_metadata, f, indent=2)
        
        except Exception as e:
            print(f"Warning: Could not save persisted data: {str(e)}")
    
    def _load_persisted_data(self):
        """Load embeddings and documents from disk"""
        try:
            # Load embeddings
            embeddings_path = os.path.join(self.persist_directory, "embeddings.npy")
            if os.path.exists(embeddings_path):
                embeddings_array = np.load(embeddings_path)
                self.embeddings = list(embeddings_array)
            
            # Load documents
            documents_path = os.path.join(self.persist_directory, "documents.json")
            if os.path.exists(documents_path):
                with open(documents_path, "r") as f:
                    self.documents = json.load(f)
            
            # Load metadata
            metadata_path = os.path.join(self.persist_directory, "metadata.json")
            if os.path.exists(metadata_path):
                with open(metadata_path, "r") as f:
                    self.documents_metadata = json.load(f)
            
            print(f"✓ Loaded {len(self.documents)} documents from storage")
        
        except Exception as e:
            print(f"Warning: Could not load persisted data: {str(e)}")
