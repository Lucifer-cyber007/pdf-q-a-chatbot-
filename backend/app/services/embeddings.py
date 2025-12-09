from sentence_transformers import SentenceTransformer
import chromadb
from typing import List, Dict
from app.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmbeddingService:
    """Service for generating embeddings and managing vector database"""
    
    def __init__(self):
        """Initialize embedding model and ChromaDB client"""
        logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
        self.model = SentenceTransformer(settings.EMBEDDING_MODEL)
        
        # Initialize ChromaDB client with persistent storage
        self.client = chromadb.PersistentClient(
            path=str(settings.CHROMA_DB_DIR)
        )
        logger.info(f"ChromaDB initialized at: {settings.CHROMA_DB_DIR}")
    
    def create_collection(self, collection_name: str):
        """
        Create or get a collection in ChromaDB
        
        Args:
            collection_name: Name of the collection
        
        Returns:
            ChromaDB collection object
        """
        try:
            collection = self.client.get_or_create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"}  # Use cosine similarity
            )
            logger.info(f"Collection '{collection_name}' ready")
            return collection
        except Exception as e:
            logger.error(f"Error creating collection: {str(e)}")
            raise
    
    def add_documents(self, collection_name: str, chunks: List[Dict]):
        """
        Add document chunks to a collection with embeddings
        
        Args:
            collection_name: Name of the collection
            chunks: List of chunk dictionaries with text and metadata
        """
        try:
            collection = self.create_collection(collection_name)
            
            # Extract texts for embedding
            texts = [chunk["text"] for chunk in chunks]
            
            logger.info(f"Generating embeddings for {len(texts)} chunks...")
            
            # Generate embeddings (batch processing for efficiency)
            embeddings = self.model.encode(
                texts,
                show_progress_bar=True,
                batch_size=32
            ).tolist()
            
            logger.info("Embeddings generated successfully")
            
            # Prepare metadata
            metadatas = []
            for chunk in chunks:
                metadata = chunk["metadata"].copy()
                metadata["page"] = str(chunk["page"])  # ChromaDB requires string values
                metadatas.append(metadata)
            
            # Generate unique IDs
            ids = [f"{collection_name}_chunk_{i}" for i in range(len(chunks))]
            
            # Add to collection in batches
            batch_size = 100
            for i in range(0, len(texts), batch_size):
                batch_end = min(i + batch_size, len(texts))
                
                collection.add(
                    embeddings=embeddings[i:batch_end],
                    documents=texts[i:batch_end],
                    metadatas=metadatas[i:batch_end],
                    ids=ids[i:batch_end]
                )
                
                logger.info(f"Added batch {i//batch_size + 1}: {batch_end}/{len(texts)} chunks")
            
            logger.info(f"Successfully added {len(texts)} documents to '{collection_name}'")
        
        except Exception as e:
            logger.error(f"Error adding documents: {str(e)}")
            raise
    
    def list_collections(self) -> List[str]:
        """
        List all collections in the database
        
        Returns:
            List of collection names
        """
        try:
            collections = self.client.list_collections()
            return [col.name for col in collections]
        except Exception as e:
            logger.error(f"Error listing collections: {str(e)}")
            return []
    
    def delete_collection(self, collection_name: str):
        """
        Delete a collection from the database
        
        Args:
            collection_name: Name of collection to delete
        """
        try:
            self.client.delete_collection(name=collection_name)
            logger.info(f"Deleted collection: {collection_name}")
        except Exception as e:
            logger.error(f"Error deleting collection: {str(e)}")
            raise
    
    def get_collection_count(self, collection_name: str) -> int:
        """
        Get the number of documents in a collection
        
        Args:
            collection_name: Name of the collection
        
        Returns:
            Number of documents
        """
        try:
            collection = self.client.get_collection(name=collection_name)
            return collection.count()
        except Exception as e:
            logger.error(f"Error getting collection count: {str(e)}")
            return 0