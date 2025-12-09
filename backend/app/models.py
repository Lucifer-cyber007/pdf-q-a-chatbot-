from pydantic import BaseModel, Field
from typing import List, Optional, Dict

class UploadResponse(BaseModel):
    """Response model for PDF upload"""
    message: str
    collection_name: str
    chunks_created: int
    filename: str

class QuestionRequest(BaseModel):
    """Request model for asking questions"""
    collection_name: str = Field(..., description="Name of the PDF collection to query")
    question: str = Field(..., description="Question to ask about the PDF")
    conversation_history: Optional[List[Dict[str, str]]] = Field(
        default=[],
        description="Previous conversation messages for context"
    )
    top_k: Optional[int] = Field(
        default=3,
        description="Number of document chunks to retrieve"
    )
    conversation_id: Optional[str] = Field(
        default=None,
        description="Unique identifier for the conversation session"
    )

class AnswerResponse(BaseModel):
    """Response model for answers"""
    answer: str
    citations: List[str]
    source_chunks: List[str]
    collection_name: str

class PDFChunk(BaseModel):
    """Model for a PDF text chunk"""
    text: str
    page: int
    metadata: Dict[str, str]

class ErrorResponse(BaseModel):
    """Error response model"""
    error: str
    detail: Optional[str] = None

class CollectionInfo(BaseModel):
    """Information about a document collection"""
    name: str
    num_documents: int
    created_at: Optional[str] = None