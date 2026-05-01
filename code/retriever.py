"""
Retrieval system using ChromaDB for semantic search over documentation.
Indexes all markdown files in data/ and retrieves relevant chunks for queries.
"""
import os
import json
from pathlib import Path
from typing import List, Dict, Any
import chromadb
from chromadb.config import Settings

from config import CHROMA_DB_PATH, CHROMA_COLLECTION_NAME, TOP_K_DOCS, DATA_DIR

class DocumentRetriever:
    """Manages ChromaDB indexing and retrieval of support documentation."""
    
    def __init__(self, reset: bool = False):
        """Initialize Chroma client and collection."""
        self.client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
        self.collection = None
        self.docs_indexed = 0
        
        # Reset if requested (useful for fresh indexing)
        if reset:
            try:
                self.client.delete_collection(name=CHROMA_COLLECTION_NAME)
            except:
                pass
        
        self._init_collection()
    
    def _init_collection(self):
        """Initialize or get existing collection."""
        try:
            self.collection = self.client.get_collection(name=CHROMA_COLLECTION_NAME)
            print(f"[OK] Loaded existing ChromaDB collection: {self.collection.count()} docs")
        except:
            self.collection = self.client.create_collection(
                name=CHROMA_COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"}
            )
            print(f"[OK] Created new ChromaDB collection")
    
    def build_index(self, force_rebuild: bool = False) -> int:
        """
        Scan data/ directory and index all markdown files.
        Returns number of documents indexed.
        """
        if self.collection.count() > 0 and not force_rebuild:
            print(f"[OK] ChromaDB already indexed: {self.collection.count()} documents")
            return self.collection.count()
        
        data_path = Path(DATA_DIR)
        if not data_path.exists():
            print(f"[ERR] Data directory not found: {DATA_DIR}")
            return 0
        
        doc_id = 0
        documents = []
        metadatas = []
        ids = []
        
        # Scan all markdown files
        for domain in ["claude", "hackerrank", "visa"]:
            domain_path = data_path / domain
            if not domain_path.exists():
                continue
            
            md_files = list(domain_path.rglob("*.md"))
            print(f"  [INFO] Indexing {len(md_files)} files from {domain}/...")
            
            for md_file in md_files:
                try:
                    with open(md_file, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                    
                    if not content.strip():
                        continue
                    
                    # Split into chunks if too large
                    chunks = self._chunk_text(content, chunk_size=1000)
                    
                    for chunk_idx, chunk in enumerate(chunks):
                        doc_id += 1
                        rel_path = str(md_file.relative_to(data_path))
                        
                        documents.append(chunk)
                        ids.append(f"doc_{doc_id}")
                        metadatas.append({
                            "source": rel_path,
                            "domain": domain,
                            "filename": md_file.stem,
                            "chunk": chunk_idx
                        })
                        
                        # Batch insert every 100 docs
                        if len(documents) >= 100:
                            self.collection.add(
                                documents=documents,
                                metadatas=metadatas,
                                ids=ids
                            )
                            documents, metadatas, ids = [], [], []
                
                except Exception as e:
                    print(f"  [ERR] Error indexing {md_file}: {e}")
        
        # Insert remaining documents
        if documents:
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
        
        self.docs_indexed = self.collection.count()
        print(f"[OK] Indexed {self.docs_indexed} document chunks")
        return self.docs_indexed
    
    def _chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 100) -> List[str]:
        """Split text into overlapping chunks."""
        chunks = []
        for i in range(0, len(text), chunk_size - overlap):
            chunks.append(text[i:i + chunk_size])
        return chunks
    
    def retrieve(self, query: str, top_k: int = None) -> List[Dict[str, Any]]:
        """
        Retrieve top-k most relevant documents for a query.
        
        Args:
            query: Search query
            top_k: Number of results (default: TOP_K_DOCS from config)
        
        Returns:
            List of documents with metadata
        """
        if top_k is None:
            top_k = TOP_K_DOCS
        
        results = self.collection.query(
            query_texts=[query],
            n_results=top_k
        )
        
        if not results or not results["documents"]:
            return []
        
        # Format results
        formatted = []
        for i, doc in enumerate(results["documents"][0]):
            formatted.append({
                "content": doc,
                "distance": results["distances"][0][i] if results["distances"] else 0,
                "metadata": results["metadatas"][0][i] if results["metadatas"] else {}
            })
        
        return formatted
    
    def retrieve_by_domain(self, query: str, domain: str, top_k: int = None) -> List[Dict[str, Any]]:
        """
        Retrieve documents filtered by domain (claude, hackerrank, visa).
        """
        if top_k is None:
            top_k = TOP_K_DOCS
        
        results = self.collection.query(
            query_texts=[query],
            n_results=top_k * 2,  # Fetch more, then filter
            where={"domain": {"$eq": domain}}
        )
        
        if not results or not results["documents"]:
            return []
        
        formatted = []
        for i, doc in enumerate(results["documents"][0][:top_k]):
            formatted.append({
                "content": doc,
                "distance": results["distances"][0][i] if results["distances"] else 0,
                "metadata": results["metadatas"][0][i] if results["metadatas"] else {}
            })
        
        return formatted


def get_retriever(reset: bool = False) -> DocumentRetriever:
    """Factory function to get or create retriever instance."""
    return DocumentRetriever(reset=reset)
