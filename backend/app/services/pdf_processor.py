import PyPDF2
from typing import List, Dict
from app.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PDFProcessor:
    """Service for processing PDF files and extracting text"""
    
    def __init__(self):
        """Initialize PDF processor using settings from config"""
        self.chunk_size = settings.CHUNK_SIZE
        self.chunk_overlap = settings.CHUNK_OVERLAP
    
    def extract_text_with_pages(self, pdf_path: str) -> List[Dict]:
        """
        Extract text from PDF file, preserving page numbers
        
        Args:
            pdf_path: Path to PDF file
        
        Returns:
            List of dictionaries containing text chunks with metadata
        """
        chunks = []
        
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                total_pages = len(pdf_reader.pages)
                
                logger.info(f"Processing PDF with {total_pages} pages")
                
                for page_num, page in enumerate(pdf_reader.pages, start=1):
                    try:
                        # Extract text from page
                        text = page.extract_text()
                        
                        if text.strip():  # Only process non-empty pages
                            # Split page text into chunks
                            page_chunks = self._chunk_text(text, page_num)
                            chunks.extend(page_chunks)
                            
                            logger.info(f"Processed page {page_num}/{total_pages}: {len(page_chunks)} chunks")
                    
                    except Exception as e:
                        logger.warning(f"Error processing page {page_num}: {str(e)}")
                        continue
            
            logger.info(f"Total chunks created: {len(chunks)}")
            return chunks
        
        except Exception as e:
            logger.error(f"Error reading PDF: {str(e)}")
            raise Exception(f"Failed to process PDF: {str(e)}")
    
    def _chunk_text(
        self,
        text: str,
        page_num: int
    ) -> List[Dict]:
        """
        Split text into overlapping chunks
        
        Args:
            text: Text to chunk
            page_num: Page number for metadata
        
        Returns:
            List of chunk dictionaries
        """
        chunks = []
        text = text.strip()
        
        # If text is shorter than chunk size, return as single chunk
        if len(text) <= self.chunk_size:
            return [{
                "text": text,
                "page": page_num,
                "metadata": {
                    "source": f"page_{page_num}",
                    "chunk_index": 0
                }
            }]
        
        # Split into overlapping chunks
        start = 0
        chunk_index = 0
        
        while start < len(text):
            # Calculate end position
            end = start + self.chunk_size
            
            # If not at the end, try to break at sentence boundary
            if end < len(text):
                # Look for sentence endings (., !, ?) near the chunk boundary
                boundary_window = text[end-50:end+50] if end > 50 else text[start:end+50]
                sentence_endings = ['.', '!', '?', '\n']
                
                # Find the last sentence ending in the window
                last_ending = -1
                for ending in sentence_endings:
                    pos = boundary_window.rfind(ending)
                    if pos > last_ending:
                        last_ending = pos
                
                # Adjust end position if we found a sentence ending
                if last_ending != -1:
                    end = start + (end - 50) + last_ending + 1
            
            # Extract chunk
            chunk_text = text[start:end].strip()
            
            if chunk_text:  # Only add non-empty chunks
                chunks.append({
                    "text": chunk_text,
                    "page": page_num,
                    "metadata": {
                        "source": f"page_{page_num}",
                        "chunk_index": chunk_index
                    }
                })
                chunk_index += 1
            
            # Move start position with overlap
            start = end - self.chunk_overlap
        
        return chunks
    
    def extract_metadata(self, pdf_path: str) -> Dict:
        """
        Extract metadata from PDF file
        
        Args:
            pdf_path: Path to PDF file
        
        Returns:
            Dictionary containing PDF metadata
        """
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                metadata = pdf_reader.metadata
                
                return {
                    "title": metadata.get("/Title", "Unknown"),
                    "author": metadata.get("/Author", "Unknown"),
                    "pages": len(pdf_reader.pages),
                    "creator": metadata.get("/Creator", "Unknown"),
                }
        except Exception as e:
            logger.error(f"Error extracting metadata: {str(e)}")
            return {}