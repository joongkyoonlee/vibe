import chromadb
from chromadb.config import Settings
from typing import List, Dict
import uuid
from ..core.config import settings


class VectorDBService:
    """Chroma Vector Database Service for document embeddings"""
    
    def __init__(self):
        self.client = chromadb.Client(Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory=settings.CHROMA_DB_DIR
        ))
        self.collection = self._get_or_create_collection()
    
    def _get_or_create_collection(self):
        """Get or create the documents collection"""
        try:
            return self.client.get_collection("documents")
        except:
            return self.client.create_collection(
                name="documents",
                metadata={"description": "Document embeddings for semantic search"}
            )
    
    def add_document(self, document_id: int, text_chunks: List[str], metadata: Dict = None):
        """Add document chunks to vector database"""
        ids = [f"doc_{document_id}_chunk_{i}" for i in range(len(text_chunks))]
        metadatas = [{"document_id": document_id, "chunk_index": i, **(metadata or {})} 
                     for i in range(len(text_chunks))]
        
        self.collection.add(
            ids=ids,
            documents=text_chunks,
            metadatas=metadatas
        )
    
    def search_similar(self, query: str, n_results: int = 5, document_id: int = None) -> List[Dict]:
        """Search for similar document chunks"""
        where_filter = {"document_id": document_id} if document_id else None
        
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results,
            where=where_filter
        )
        
        return {
            "documents": results["documents"][0] if results["documents"] else [],
            "metadatas": results["metadatas"][0] if results["metadatas"] else [],
            "distances": results["distances"][0] if results["distances"] else []
        }
    
    def delete_document(self, document_id: int):
        """Delete all chunks for a document"""
        self.collection.delete(
            where={"document_id": document_id}
        )
    
    def get_relevant_context(self, query: str, document_id: int = None, max_chunks: int = 3) -> str:
        """Get relevant context for a query from vector database"""
        results = self.search_similar(query, n_results=max_chunks, document_id=document_id)
        
        if not results["documents"]:
            return ""
        
        # Combine relevant chunks
        context = "\n\n".join(results["documents"])
        return context
