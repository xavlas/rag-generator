"""
Module for processing PDF documents and extracting text chunks
"""
import PyPDF2
from typing import List
import re


class DocumentProcessor:
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Initialize document processor
        
        Args:
            chunk_size: Size of text chunks in characters
            chunk_overlap: Overlap between chunks in characters
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def process_pdf(self, pdf_path: str) -> List[dict]:
        """
        Process a PDF file and return text chunks
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            List of chunks with metadata
        """
        text = self._extract_text_from_pdf(pdf_path)
        chunks = self._chunk_text(text, pdf_path)
        return chunks
    
    def process_text(self, text_path: str) -> List[dict]:
        """
        Process a text file and return text chunks
        
        Args:
            text_path: Path to the text file
            
        Returns:
            List of chunks with metadata
        """
        try:
            with open(text_path, 'r', encoding='utf-8') as file:
                text = file.read()
        except Exception as e:
            raise Exception(f"Error reading text file: {str(e)}")
        
        chunks = self._chunk_text(text, text_path)
        return chunks
    
    def _extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF"""
        text = ""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                num_pages = len(pdf_reader.pages)
                
                for page_num in range(num_pages):
                    page = pdf_reader.pages[page_num]
                    text += f"\n[Page {page_num + 1}]\n"
                    text += page.extract_text()
        
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")
        
        return text
    
    def _chunk_text(self, text: str, pdf_path: str) -> List[dict]:
        """
        Split text into overlapping chunks
        
        Args:
            text: Full text to chunk
            pdf_path: Path to source PDF for metadata
            
        Returns:
            List of chunk dictionaries with text and metadata
        """
        chunks = []
        words = text.split()
        current_chunk = []
        current_size = 0
        
        for word in words:
            word_size = len(word) + 1
            
            if current_size + word_size > self.chunk_size and current_chunk:
                chunk_text = " ".join(current_chunk)
                chunks.append({
                    "text": chunk_text,
                    "source": pdf_path,
                    "chunk_index": len(chunks)
                })
                
                # Overlap: keep last part of chunk
                words_to_keep = int(self.chunk_overlap / (current_size / len(current_chunk)))
                current_chunk = current_chunk[-words_to_keep:]
                current_size = sum(len(w) for w in current_chunk) + len(current_chunk)
            
            current_chunk.append(word)
            current_size += word_size
        
        # Add last chunk
        if current_chunk:
            chunks.append({
                "text": " ".join(current_chunk),
                "source": pdf_path,
                "chunk_index": len(chunks)
            })
        
        return chunks
