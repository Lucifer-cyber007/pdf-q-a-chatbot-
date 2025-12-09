from typing import List, Dict, Optional
import logging
from collections import defaultdict

logger = logging.getLogger(__name__)

class HistoryManager:
    """
    Manages conversation history in-memory.
    Note: History is lost when the server restarts.
    """
    
    def __init__(self):
        # Dict mapping conversation_id to list of messages
        self._conversations: Dict[str, List[Dict[str, str]]] = defaultdict(list)
        logger.info("HistoryManager initialized")
    
    def get_history(self, conversation_id: str) -> List[Dict[str, str]]:
        """Retrieve history for a given conversation ID"""
        return self._conversations.get(conversation_id, [])
    
    def add_message(self, conversation_id: str, role: str, content: str):
        """Add a message to the conversation history"""
        self._conversations[conversation_id].append({
            "role": role,
            "content": content
        })
    
    def clear_history(self, conversation_id: str):
        """Clear history for a specific conversation"""
        if conversation_id in self._conversations:
            del self._conversations[conversation_id]

# Global instance
history_manager = HistoryManager()
