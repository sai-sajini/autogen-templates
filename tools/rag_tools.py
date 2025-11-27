"""
RAG (Retrieval Augmented Generation) tools for AutoGen agents.
Provides document embedding, storage, and retrieval capabilities using ChromaDB.
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer


class RAGSystem:
    """RAG system for document storage and retrieval."""
    
    def __init__(
        self,
        collection_name: str = "autogen_docs",
        persist_directory: str = "./data/chroma_db",
        embedding_model: str = "all-MiniLM-L6-v2"
    ):
        """
        Initialize RAG system.
        
        Args:
            collection_name: Name of the ChromaDB collection
            persist_directory: Directory to persist the database
            embedding_model: Sentence transformer model name
        """
        self.collection_name = collection_name
        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=str(self.persist_directory)
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "AutoGen document collection"}
        )
        
        # Initialize embedding model
        self.embedding_model = SentenceTransformer(embedding_model)
    
    def add_documents(
        self,
        documents: List[str],
        metadatas: Optional[List[Dict]] = None,
        ids: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Add documents to the collection.
        
        Args:
            documents: List of document texts
            metadatas: Optional list of metadata dictionaries
            ids: Optional list of document IDs
            
        Returns:
            Dictionary with operation status
        """
        try:
            # Generate IDs if not provided
            if ids is None:
                ids = [f"doc_{i}" for i in range(len(documents))]
            
            # Generate embeddings
            embeddings = self.embedding_model.encode(documents).tolist()
            
            # Add to collection
            self.collection.add(
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )
            
            return {
                "status": "success",
                "message": f"Added {len(documents)} documents",
                "document_count": len(documents)
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "message": "Failed to add documents"
            }
    
    def search(
        self,
        query: str,
        n_results: int = 5,
        where: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Search for relevant documents.
        
        Args:
            query: Search query
            n_results: Number of results to return
            where: Optional metadata filter
            
        Returns:
            Dictionary with search results
        """
        try:
            # Generate query embedding
            query_embedding = self.embedding_model.encode([query]).tolist()[0]
            
            # Search collection
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=where
            )
            
            # Format results
            formatted_results = []
            for i in range(len(results['ids'][0])):
                formatted_results.append({
                    "id": results['ids'][0][i],
                    "document": results['documents'][0][i],
                    "metadata": results['metadatas'][0][i] if results['metadatas'][0] else {},
                    "distance": results['distances'][0][i] if 'distances' in results else None
                })
            
            return {
                "status": "success",
                "query": query,
                "result_count": len(formatted_results),
                "results": formatted_results
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "message": "Failed to search documents"
            }
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the collection."""
        try:
            count = self.collection.count()
            
            return {
                "status": "success",
                "collection_name": self.collection_name,
                "document_count": count,
                "persist_directory": str(self.persist_directory)
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "message": "Failed to get collection stats"
            }


# Global RAG instance
_rag_instance: Optional[RAGSystem] = None


def initialize_rag(
    collection_name: str = "autogen_docs",
    persist_directory: str = "./data/chroma_db",
    embedding_model: str = "all-MiniLM-L6-v2"
) -> str:
    """
    Initialize the RAG system.
    
    Args:
        collection_name: Name of the collection
        persist_directory: Directory to persist data
        embedding_model: Embedding model name
        
    Returns:
        JSON string with initialization status
    """
    global _rag_instance
    
    try:
        _rag_instance = RAGSystem(
            collection_name=collection_name,
            persist_directory=persist_directory,
            embedding_model=embedding_model
        )
        
        stats = _rag_instance.get_collection_stats()
        
        return json.dumps({
            "status": "success",
            "message": "RAG system initialized successfully",
            **stats
        }, indent=2)
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "error": str(e),
            "message": "Failed to initialize RAG system"
        })


def add_documents(documents: List[str], metadatas: Optional[List[Dict]] = None) -> str:
    """
    Add documents to the RAG system.
    
    Args:
        documents: List of document texts
        metadatas: Optional metadata for each document
        
    Returns:
        JSON string with operation status
    """
    global _rag_instance
    
    if _rag_instance is None:
        initialize_rag()
    
    try:
        result = _rag_instance.add_documents(documents, metadatas)
        return json.dumps(result, indent=2)
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "error": str(e),
            "message": "Failed to add documents"
        })


def search_documents(query: str, n_results: int = 5) -> str:
    """
    Search for relevant documents in the RAG system.
    
    Args:
        query: Search query
        n_results: Number of results to return
        
    Returns:
        JSON string with search results
    """
    global _rag_instance
    
    if _rag_instance is None:
        return json.dumps({
            "status": "error",
            "message": "RAG system not initialized. Call initialize_rag() first."
        })
    
    try:
        result = _rag_instance.search(query, n_results)
        return json.dumps(result, indent=2)
        
    except Exception as e:
        return json.dumps({
            "status": "error",
            "error": str(e),
            "message": "Failed to search documents"
        })


def get_relevant_context(query: str, n_results: int = 3) -> str:
    """
    Get relevant context for a query (simplified version of search).
    Returns just the concatenated document text.
    
    Args:
        query: Search query
        n_results: Number of documents to retrieve
        
    Returns:
        Concatenated text from relevant documents
    """
    global _rag_instance
    
    if _rag_instance is None:
        return "RAG system not initialized."
    
    try:
        result = _rag_instance.search(query, n_results)
        
        if result["status"] == "success" and result["results"]:
            contexts = [r["document"] for r in result["results"]]
            return "\n\n---\n\n".join(contexts)
        else:
            return "No relevant context found."
            
    except Exception as e:
        return f"Error retrieving context: {str(e)}"


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
    """
    Split text into overlapping chunks.
    
    Args:
        text: Text to chunk
        chunk_size: Size of each chunk in characters
        overlap: Overlap between chunks
        
    Returns:
        List of text chunks
    """
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start = end - overlap
    
    return chunks


# Tool definitions for AutoGen function calling
RAG_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_documents",
            "description": "Search for relevant documents in the knowledge base using semantic search.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query to find relevant documents"
                    },
                    "n_results": {
                        "type": "integer",
                        "description": "Number of results to return (default: 5)",
                        "default": 5
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_relevant_context",
            "description": "Get relevant context from the knowledge base for answering questions.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Query to find relevant context"
                    },
                    "n_results": {
                        "type": "integer",
                        "description": "Number of documents to retrieve (default: 3)",
                        "default": 3
                    }
                },
                "required": ["query"]
            }
        }
    }
]
