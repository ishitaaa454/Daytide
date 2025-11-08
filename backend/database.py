"""
Database layer for storing conversations and maintaining memory
"""
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from pymongo.server_api import ServerApi
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from .config import settings
import logging
import certifi
import uuid

logger = logging.getLogger(__name__)


class Database:
    """MongoDB database handler with in-memory fallback"""
    
    def __init__(self):
        self._use_memory = False
        self._memory_conversations: List[Dict] = []
        self._memory_memories: Dict[str, Dict[str, str]] = {}
        
        try:
            self.client = MongoClient(
                settings.mongodb_uri,
                server_api=ServerApi("1"),
                tls=True,
                tlsCAFile=certifi.where(),
                tlsAllowInvalidCertificates=settings.mongodb_tls_allow_invalid_certificates,
                serverSelectionTimeoutMS=5000,
            )
            # Force a connection test
            self.client.admin.command("ping")
            self.db = self.client[settings.mongodb_db_name]
            self.conversations = self.db.conversations
            self.memories = self.db.memories
            logger.info("Connected to MongoDB successfully")
        except PyMongoError as exc:
            logger.error("MongoDB unavailable, falling back to in-memory store: %s", exc)
            self._use_memory = True
            self.client = None
            self.db = None
            self.conversations = None
            self.memories = None
    
    # ------------------------------------------------------------------
    # Helpers for in-memory storage
    # ------------------------------------------------------------------
    def _memory_save_message(self, message_doc: Dict) -> Dict:
        message_doc = message_doc.copy()
        message_doc.setdefault("_id", str(uuid.uuid4()))
        message_doc.setdefault("timestamp", datetime.utcnow().isoformat())
        self._memory_conversations.append(message_doc)
        return message_doc
    
    def _memory_get_conversations(self, from_number: str, limit: int) -> List[Dict]:
        filtered = [m for m in self._memory_conversations if m.get("from_number") == from_number]
        filtered.sort(key=lambda x: x.get("timestamp", ""))
        return filtered[-limit:]
    
    def _memory_save_memory(self, from_number: str, key: str, value: str):
        self._memory_memories.setdefault(from_number, {})[key] = value
    
    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def save_message(self, from_number: str, message_body: str,
                     is_bot: bool, metadata: Optional[Dict] = None):
        """Save a message to the database"""
        message_doc = {
            "from_number": from_number,
            "message_body": message_body,
            "is_bot": is_bot,
            "timestamp": datetime.utcnow(),
            "metadata": metadata or {}
        }
        
        if self._use_memory:
            saved = self._memory_save_message(message_doc)
            logger.info("[Memory DB] Saved message: %s", message_body[:50])
            return saved
        
        try:
            self.conversations.insert_one(message_doc)
            logger.info("Saved message: %s", message_body[:50])
            return message_doc
        except Exception as e:
            logger.error("Error saving message: %s", e)
            raise
    
    def get_recent_conversations(self, from_number: str, limit: int = 10) -> List[Dict]:
        """Get recent conversation history for context"""
        if self._use_memory:
            return self._memory_get_conversations(from_number, limit)
        
        try:
            conversations = list(
                self.conversations.find(
                    {"from_number": from_number}
                ).sort("timestamp", -1).limit(limit)
            )
            # Convert ObjectId to string for JSON serialization
            for conv in conversations:
                conv["_id"] = str(conv["_id"])
                if "timestamp" in conv and not isinstance(conv["timestamp"], str):
                    conv["timestamp"] = conv["timestamp"].isoformat()
            return list(reversed(conversations))  # Return in chronological order
        except Exception as e:
            logger.error("Error fetching conversations: %s", e)
            return []
    
    def get_yesterday_summary(self, from_number: str) -> Optional[str]:
        """Get a summary of yesterday's conversation for continuity"""
        start = (datetime.utcnow() - timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        end = start.replace(hour=23, minute=59, second=59)
        
        if self._use_memory:
            messages = [
                conv["message_body"]
                for conv in self._memory_conversations
                if conv.get("from_number") == from_number
                and start.isoformat() <= conv.get("timestamp", "") <= end.isoformat()
            ]
            return " ".join(messages) if messages else None
        
        try:
            yesterday_convs = list(
                self.conversations.find({
                    "from_number": from_number,
                    "timestamp": {
                        "$gte": start,
                        "$lt": end
                    }
                }).sort("timestamp", 1)
            )
            
            if yesterday_convs:
                messages = [conv["message_body"] for conv in yesterday_convs]
                return " ".join(messages)
            return None
        except Exception as e:
            logger.error("Error fetching yesterday's summary: %s", e)
            return None
    
    def save_memory(self, from_number: str, key: str, value: str):
        """Save a memory/context for future conversations"""
        if self._use_memory:
            self._memory_save_memory(from_number, key, value)
            return
        
        try:
            self.memories.update_one(
                {"from_number": from_number, "key": key},
                {"$set": {
                    "value": value,
                    "updated_at": datetime.utcnow()
                }},
                upsert=True
            )
        except Exception as e:
            logger.error("Error saving memory: %s", e)
    
    def get_memory(self, from_number: str, key: str) -> Optional[str]:
        """Retrieve a saved memory"""
        if self._use_memory:
            return self._memory_memories.get(from_number, {}).get(key)
        
        try:
            memory = self.memories.find_one({"from_number": from_number, "key": key})
            return memory["value"] if memory else None
        except Exception as e:
            logger.error("Error retrieving memory: %s", e)
            return None
    
    def get_all_memories(self, from_number: str) -> Dict[str, str]:
        """Get all memories for a user"""
        if self._use_memory:
            return self._memory_memories.get(from_number, {}).copy()
        
        try:
            memories = self.memories.find({"from_number": from_number})
            return {mem["key"]: mem["value"] for mem in memories}
        except Exception as e:
            logger.error("Error retrieving all memories: %s", e)
            return {}


# Global database instance
db = Database()

