from fastapi import APIRouter, UploadFile, File, HTTPException
from app.models import UploadResponse
from app.services.pdf_processor import PDFProcessor
from app.services.embeddings import EmbeddingService
from app.config import settings
from typing import List
import logging
import re
import hashlib

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter()

def sanitize_collection_name(filename: str) -> str:
    """
    Create a ChromaDB-compatible collection name from filename.

    ChromaDB collection name requirements:
    - 3-63 characters
    - Starts and ends with alphanumeric character
    - Contains only alphanumeric characters, underscores, or hyphens
    - No two consecutive periods
    - Not a valid IPv4 address
    """
    # Remove .pdf extension and convert to lowercase
    name = filename.replace('.pdf', '').lower()

    # Replace spaces and special characters with underscores
    name = re.sub(r'[^a-z0-9_-]', '_', name)

    # Remove consecutive underscores
    name = re.sub(r'_+', '_', name)
    
    # Handle extremely long names by using a hash early
    if len(name) > 50:
        hash_suffix = hashlib.md5(name.encode()).hexdigest()[:8]
        # Truncate to 45 chars to leave room for hash and underscore (54 total)
        name = name[:45] + '_' + hash_suffix

    # Remove leading/trailing underscores and non-alphanumeric chars
    name = name.strip('_')
    
    # Ensure it starts with alphanumeric
    while name and not name[0].isalnum():
        name = name[1:]
    
    # Ensure it ends with alphanumeric
    while name and not name[-1].isalnum():
        name = name[:-1]

    # If name became empty or too short after stripping
    if not name:
        name = 'pdf_collection'
    
    if len(name) < 3:
        name = name + 'pdf'[:3-len(name)]

    # Final safety check
    if not name[0].isalnum():
        name = 'a' + name
    if not name[-1].isalnum():
        name = name + 'a'

    return name

# Lazy initialization - create instances only when endpoints are called
_pdf_processor = None
_embedding_service = None

def get_pdf_processor():
    """Get or create PDF processor instance"""
    global _pdf_processor
    if _pdf_processor is None:
        _pdf_processor = PDFProcessor()
    return _pdf_processor

def get_embedding_service():
    """Get or create embedding service instance"""
    global _embedding_service
    if _embedding_service is None:
        # Initialize WITHOUT any parameters (uses settings from config.py)
        _embedding_service = EmbeddingService()
    return _embedding_service

@router.post("/upload", response_model=UploadResponse)
async def upload_pdf(file: UploadFile = File(...)):
    """
    Upload a PDF file and process it for question-answering
    
    Args:
        file: PDF file to upload
    
    Returns:
        UploadResponse with collection name and processing info
    """
    try:
        # Validate file extension
        if not file.filename.endswith('.pdf'):
            raise HTTPException(
                status_code=400,
                detail="Only PDF files are allowed"
            )
        
        # Validate file size
        file_content = await file.read()
        if len(file_content) > settings.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File size exceeds {settings.MAX_FILE_SIZE / (1024*1024)}MB limit"
            )
        
        # Save PDF to uploads directory
        file_path = settings.UPLOADS_DIR / file.filename
        
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        logger.info(f"Saved PDF: {file.filename}")
        
        # Get services (lazy initialization)
        pdf_processor = get_pdf_processor()
        embedding_service = get_embedding_service()
        
        # Extract text from PDF
        chunks = pdf_processor.extract_text_with_pages(str(file_path))
        
        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="Could not extract text from PDF. File might be empty or corrupted."
            )
        
        logger.info(f"Extracted {len(chunks)} chunks from PDF")

        # Create collection name (sanitize filename for ChromaDB compatibility)
        collection_name = sanitize_collection_name(file.filename)

        # Store embeddings in ChromaDB
        embedding_service.add_documents(collection_name, chunks)
        
        logger.info(f"Created collection: {collection_name}")
        
        return UploadResponse(
            message="PDF uploaded and processed successfully",
            collection_name=collection_name,
            chunks_created=len(chunks),
            filename=file.filename
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing PDF: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing PDF: {str(e)}"
        )

@router.get("/collections", response_model=List[str])
async def list_collections():
    """
    List all available PDF collections
    
    Returns:
        List of collection names
    """
    try:
        embedding_service = get_embedding_service()
        collections = embedding_service.list_collections()
        return collections
    except Exception as e:
        logger.error(f"Error listing collections: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error listing collections: {str(e)}"
        )

@router.delete("/collections/{collection_name}")
async def delete_collection(collection_name: str):
    """
    Delete a PDF collection
    
    Args:
        collection_name: Name of collection to delete
    
    Returns:
        Success message
    """
    try:
        embedding_service = get_embedding_service()
        embedding_service.delete_collection(collection_name)
        return {"message": f"Collection '{collection_name}' deleted successfully"}
    except Exception as e:
        logger.error(f"Error deleting collection: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error deleting collection: {str(e)}"
        )