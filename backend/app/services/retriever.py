from sentence_transformers import SentenceTransformer
import chromadb
from groq import Groq
from typing import List, Dict, Optional
from app.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RAGRetriever:
    """Service for retrieval-augmented generation (RAG)"""
    
    def __init__(self):
        """Initialize retriever with embedding model, vector DB, and LLM"""
        logger.info("Initializing RAG Retriever...")
        
        # Load embedding model
        logger.info(f"Loading embedding model: {settings.EMBEDDING_MODEL}")
        self.embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
        
        # Initialize ChromaDB client
        self.chroma_client = chromadb.PersistentClient(
            path=str(settings.CHROMA_DB_DIR)
        )
        logger.info(f"ChromaDB initialized at: {settings.CHROMA_DB_DIR}")
        
        # Initialize Groq client
        try:
            settings.validate_api_key()
            self.groq_client = Groq(api_key=settings.GROQ_API_KEY)
            logger.info("Groq client initialized successfully")
        except ValueError as e:
            logger.error(str(e))
            raise
        except Exception as e:
            logger.error(f"Error initializing Groq client: {str(e)}")
            raise
    
    def collection_exists(self, collection_name: str) -> bool:
        """
        Check if a collection exists
        
        Args:
            collection_name: Name of the collection
        
        Returns:
            True if collection exists, False otherwise
        """
        try:
            self.chroma_client.get_collection(name=collection_name)
            return True
        except:
            return False
    
    def query(
        self,
        collection_name: str,
        question: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        top_k: int = None
    ) -> Dict:
        """
        Query the RAG system with a question
        
        Args:
            collection_name: Name of the collection to query
            question: User's question
            conversation_history: Previous conversation messages
            top_k: Number of chunks to retrieve
        
        Returns:
            Dictionary containing answer, citations, and source chunks
        """
        if top_k is None:
            top_k = settings.TOP_K_RESULTS
            
        try:
            # Get collection
            collection = self.chroma_client.get_collection(name=collection_name)
            
            logger.info(f"Querying collection '{collection_name}' with question: {question}")
            
            # Generate embedding for the question
            question_embedding = self.embedding_model.encode([question]).tolist()
            
            # Search for similar chunks
            results = collection.query(
                query_embeddings=question_embedding,
                n_results=top_k
            )
            
            # Extract results
            documents = results['documents'][0]
            metadatas = results['metadatas'][0]
            
            if not documents:
                return {
                    "answer": "I couldn't find any relevant information in the document to answer your question.",
                    "citations": [],
                    "source_chunks": []
                }
            
            # Build context from retrieved chunks
            context = "\n\n".join([
                f"[Page {meta.get('page', 'Unknown')}]: {doc}"
                for doc, meta in zip(documents, metadatas)
            ])
            
            # Extract citations (unique page numbers)
            citations = list(set([
                f"Page {meta.get('page', 'Unknown')}"
                for meta in metadatas
            ]))
            citations.sort()  # Sort page numbers
            
            logger.info(f"Retrieved {len(documents)} chunks from {len(citations)} pages")
            
            # Generate answer using LLM
            answer = self._generate_answer(
                question=question,
                context=context,
                conversation_history=conversation_history
            )
            
            return {
                "answer": answer,
                "citations": citations,
                "source_chunks": documents
            }
        
        except Exception as e:
            logger.error(f"Error in RAG query: {str(e)}")
            raise
    
    def _generate_answer(
        self,
        question: str,
        context: str,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> str:
        """
        Generate answer using Groq LLM
        
        Args:
            question: User's question
            context: Retrieved context from documents
            conversation_history: Previous conversation messages
        
        Returns:
            Generated answer
        """
        try:
            # Build system prompt
            system_prompt = """You are a helpful AI assistant that answers questions based on PDF documents.

Instructions:
1. Answer the question using ONLY the information provided in the context
2. If the context doesn't contain enough information, say "I don't have enough information in the document to answer this question."
3. Be concise and specific
4. Reference page numbers when relevant
5. If asked about something not in the context, clearly state that

Context:
{context}"""

            # Build messages for the API
            messages = [
                {
                    "role": "system",
                    "content": system_prompt.format(context=context)
                }
            ]
            
            # Add conversation history if provided
            if conversation_history:
                messages.extend(conversation_history)
            
            # Add current question
            messages.append({
                "role": "user",
                "content": question
            })
            
            logger.info("Generating answer with Groq...")
            
            # Call Groq API
            response = self.groq_client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=messages,
                temperature=settings.TEMPERATURE,
                max_tokens=settings.MAX_TOKENS
            )
            
            answer = response.choices[0].message.content
            
            logger.info("Answer generated successfully")
            
            return answer
        
        except Exception as e:
            logger.error(f"Error generating answer: {str(e)}")
            raise Exception(f"Failed to generate answer: {str(e)}")
    
    def get_collection_info(self, collection_name: str) -> Dict:
        """
        Get information about a collection
        
        Args:
            collection_name: Name of the collection
        
        Returns:
            Dictionary with collection information
        """
        try:
            collection = self.chroma_client.get_collection(name=collection_name)
            return {
                "name": collection_name,
                "count": collection.count(),
                "metadata": collection.metadata
            }
        except Exception as e:
            logger.error(f"Error getting collection info: {str(e)}")
            return {}