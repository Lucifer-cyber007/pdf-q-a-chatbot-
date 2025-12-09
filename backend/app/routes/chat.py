from fastapi import APIRouter, HTTPException
from app.models import QuestionRequest, AnswerResponse
from app.services.retriever import RAGRetriever
from app.services.history_manager import history_manager
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

# Lazy initialization - create instance only when endpoints are called
_retriever = None

def get_retriever():
    """Get or create RAG retriever instance"""
    global _retriever
    if _retriever is None:
        # Initialize WITHOUT any parameters (uses settings from config.py)
        _retriever = RAGRetriever()
    return _retriever

@router.post("/ask", response_model=AnswerResponse)
async def ask_question(request: QuestionRequest):
    """
    Ask a question about a PDF document
    
    Args:
        request: QuestionRequest containing collection name, question, and optional conversation history
    
    Returns:
        AnswerResponse with answer, citations, and source chunks
    """
    try:
        # Get retriever (lazy initialization)
        retriever = get_retriever()
        
        # Validate that collection exists
        if not retriever.collection_exists(request.collection_name):
            raise HTTPException(
                status_code=404,
                detail=f"Collection '{request.collection_name}' not found. Please upload a PDF first."
            )
        
        logger.info(f"Processing question for collection: {request.collection_name}")
        logger.info(f"Question: {request.question}")
        
        # Determine conversation history
        history = request.conversation_history
        if request.conversation_id:
            server_history = history_manager.get_history(request.conversation_id)
            if server_history:
                # Use server-side history if available
                # Note: We prefer server history if it exists, or merge them? 
                # For simplicity, we append server history to any provided history, 
                # or just use server history if provided history is empty.
                # Let's trust server history as the source of truth for that ID.
                history = server_history
                logger.info(f"Using server-side history for ID {request.conversation_id}: {len(history)} messages")
        
        # Query the RAG system
        result = retriever.query(
            collection_name=request.collection_name,
            question=request.question,
            conversation_history=history,
            top_k=request.top_k
        )
        
        # Save to history if conversation_id is present
        if request.conversation_id:
            # Add user question
            history_manager.add_message(request.conversation_id, "user", request.question)
            # Add assistant answer
            history_manager.add_message(request.conversation_id, "assistant", result["answer"])
        
        # Add collection name to response
        result["collection_name"] = request.collection_name
        
        logger.info(f"Generated answer with {len(result['citations'])} citations")
        
        return AnswerResponse(**result)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing question: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing question: {str(e)}"
        )

@router.post("/ask-multiple")
async def ask_multiple_collections(
    question: str,
    collection_names: list[str],
    top_k: int = 3
):
    """
    Ask a question across multiple PDF collections
    
    Args:
        question: Question to ask
        collection_names: List of collection names to query
        top_k: Number of results per collection
    
    Returns:
        Combined answer from multiple sources
    """
    try:
        # Get retriever (lazy initialization)
        retriever = get_retriever()
        
        all_results = []
        
        for collection_name in collection_names:
            if retriever.collection_exists(collection_name):
                result = retriever.query(
                    collection_name=collection_name,
                    question=question,
                    top_k=top_k
                )
                result["collection_name"] = collection_name
                all_results.append(result)
        
        if not all_results:
            raise HTTPException(
                status_code=404,
                detail="None of the specified collections were found"
            )
        
        # Combine results
        combined_answer = "\n\n".join([
            f"From {r['collection_name']}:\n{r['answer']}"
            for r in all_results
        ])
        
        all_citations = []
        all_chunks = []
        
        for r in all_results:
            all_citations.extend([f"{r['collection_name']}: {c}" for c in r['citations']])
            all_chunks.extend(r['source_chunks'])
        
        return {
            "answer": combined_answer,
            "citations": list(set(all_citations)),
            "source_chunks": all_chunks,
            "collections_queried": collection_names
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing multi-collection question: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing question: {str(e)}"
        )