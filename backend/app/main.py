from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
from dotenv import load_dotenv
from typing import List
from pydantic import BaseModel

from .rag_engine import RAGEngine
from .document_processor import DocumentProcessor

load_dotenv()

app = FastAPI(title="RAG Knowledge Base API", version="1.0.0")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG engine
rag_engine = RAGEngine()
doc_processor = DocumentProcessor()


class QueryRequest(BaseModel):
    query: str
    top_k: int = 3


class QueryResponse(BaseModel):
    answer: str
    sources: List[dict]


@app.on_event("startup")
async def startup_event():
    """Initialize the RAG engine on startup"""
    print("Initializing RAG engine...")
    rag_engine.initialize()


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok"}


@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload and process a PDF or text document"""
    try:
        # Support both PDF and text files
        if not (file.filename.endswith(".pdf") or file.filename.endswith(".txt")):
            raise HTTPException(status_code=400, detail="Only PDF and TXT files are supported")
        
        # Save file permanently for reload functionality
        uploaded_files_dir = "./uploaded_files"
        os.makedirs(uploaded_files_dir, exist_ok=True)
        
        file_path = f"{uploaded_files_dir}/{file.filename}"
        
        with open(file_path, "wb") as f:
            contents = await file.read()
            f.write(contents)
        
        # Process document based on file type
        if file.filename.endswith(".pdf"):
            chunks = doc_processor.process_pdf(file_path)
        else:  # .txt file
            chunks = doc_processor.process_text(file_path)
        
        # Add to RAG engine
        doc_id = rag_engine.add_documents(chunks, file.filename)
        
        return {
            "status": "success",
            "document_id": doc_id,
            "filename": file.filename,
            "chunks_created": len(chunks)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/documents/list")
async def list_documents():
    """List all loaded documents"""
    try:
        documents = rag_engine.list_documents()
        return {"documents": documents}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/documents/{doc_id}")
async def delete_document(doc_id: str):
    """Delete a document from the knowledge base"""
    try:
        rag_engine.delete_document(doc_id)
        return {"status": "success", "message": f"Document {doc_id} deleted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/documents")
async def clear_all_documents():
    """Clear all documents from the knowledge base and delete uploaded files"""
    try:
        import shutil
        
        # Clear from RAG engine
        rag_engine.clear_all_documents()
        
        # Delete all uploaded files
        uploaded_files_dir = "./uploaded_files"
        if os.path.exists(uploaded_files_dir):
            shutil.rmtree(uploaded_files_dir)
            os.makedirs(uploaded_files_dir, exist_ok=True)
        
        return {"status": "success", "message": "All documents and files cleared"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/documents/reload")
async def reload_all_documents():
    """Clear and reload all documents with current chunk settings"""
    try:
        from dotenv import load_dotenv
        
        # Reload environment variables to get updated CHUNK_SIZE and CHUNK_OVERLAP
        load_dotenv(override=True)
        
        # Get updated chunk settings
        chunk_size = int(os.getenv("CHUNK_SIZE", "1000"))
        chunk_overlap = int(os.getenv("CHUNK_OVERLAP", "200"))
        
        print(f"🔄 Reloading with CHUNK_SIZE={chunk_size}, CHUNK_OVERLAP={chunk_overlap}")
        
        # Create a new processor with updated settings
        from .document_processor import DocumentProcessor
        new_processor = DocumentProcessor(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        
        uploaded_files_dir = "./uploaded_files"
        reloaded_count = rag_engine.reload_all_documents(new_processor, uploaded_files_dir)
        
        return {
            "status": "success",
            "message": f"Successfully reloaded {reloaded_count} documents with chunk_size={chunk_size}, chunk_overlap={chunk_overlap}",
            "documents_reloaded": reloaded_count,
            "chunk_size": chunk_size,
            "chunk_overlap": chunk_overlap
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/query", response_model=QueryResponse)
async def query_rag(request: QueryRequest):
    """Query the RAG system"""
    try:
        answer, sources = rag_engine.query(request.query, top_k=request.top_k)
        return QueryResponse(answer=answer, sources=sources)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stats")
async def get_stats():
    """Get statistics about the knowledge base"""
    try:
        stats = rag_engine.get_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/config")
async def get_config():
    """Get current RAG configuration"""
    try:
        chunk_size = int(os.getenv("CHUNK_SIZE", "1000"))
        chunk_overlap = int(os.getenv("CHUNK_OVERLAP", "200"))
        return {
            "chunk_size": chunk_size,
            "chunk_overlap": chunk_overlap
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class ConfigUpdate(BaseModel):
    chunk_size: int
    chunk_overlap: int


@app.post("/api/config")
async def update_config(config: ConfigUpdate):
    """Update RAG configuration in .env file"""
    try:
        env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
        
        # Read current .env file
        with open(env_path, 'r') as f:
            lines = f.readlines()
        
        # Update values
        updated = False
        for i, line in enumerate(lines):
            if line.startswith("CHUNK_SIZE="):
                lines[i] = f"CHUNK_SIZE={config.chunk_size}\n"
                updated = True
            elif line.startswith("CHUNK_OVERLAP="):
                lines[i] = f"CHUNK_OVERLAP={config.chunk_overlap}\n"
                updated = True
        
        # If values don't exist, add them
        if not updated:
            lines.append(f"\nCHUNK_SIZE={config.chunk_size}\n")
            lines.append(f"CHUNK_OVERLAP={config.chunk_overlap}\n")
        
        # Write back
        with open(env_path, 'w') as f:
            f.writelines(lines)
        
        return {
            "status": "success",
            "message": "Configuration updated. Restart server to apply changes.",
            "chunk_size": config.chunk_size,
            "chunk_overlap": config.chunk_overlap
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
