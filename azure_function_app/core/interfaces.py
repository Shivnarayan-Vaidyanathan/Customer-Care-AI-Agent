from abc import ABC, abstractmethod
from typing import List, Dict, Any

# ==========================================
# 1. Raw Document Storage (Local Folder vs SharePoint)
# ==========================================
class IRawStorageService(ABC):
    @abstractmethod
    def upload_document(self, filename: str, file_bytes: bytes) -> str:
        """Uploads a raw PDF to storage (Blob, SharePoint, etc.) and returns the path/URL."""
        pass
        
    @abstractmethod
    def download_document(self, filename: str) -> bytes:
        """Retrieves raw PDF bytes for extraction."""
        pass

    @abstractmethod
    def list_documents(self) -> List[str]:
        """Lists all document names available in the raw storage."""
        pass

# ==========================================
# 2. Vector Store & Search (Local JSON vs Azure AI Search)
# ==========================================
class IVectorStore(ABC):
    @abstractmethod
    def save_chunks(self, chunks_data: List[Dict[str, Any]], index_name: str = "vector_index.json"):
        """Saves embedded chunks to the vector database."""
        pass

    @abstractmethod
    def search(self, query_embedding: List[float], top_k: int = 5) -> List[Any]:
        """Performs vector similarity search and returns Top K results."""
        pass

# ==========================================
# 3. History Tracking (Azurite Table vs SQL vs Online Azure Table)
# ==========================================
class IHistoryStore(ABC):
    @abstractmethod
    def save_ticket(self, ticketid: str, prompt: str, response: str, searchOutput: list, feedback: str = ""):
        pass

    @abstractmethod
    def get_all_tickets(self) -> list:
        pass

    @abstractmethod
    def search_tickets(self, ticketid: str = None, keyword: str = None) -> list:
        pass

    @abstractmethod
    def update_feedback(self, ai_response: str, feedback: str) -> bool:
        pass

# ==========================================
# 4. Embeddings & Generation
# ==========================================
class IEmbeddingService(ABC):
    @abstractmethod
    def generate_embeddings(self, texts: List[str]) -> List[List[float]]: pass
    @abstractmethod
    def generate_single_embedding(self, text: str) -> List[float]: pass

class IGenerationService(ABC):
    @abstractmethod
    def generate_response(self, prompt: str, top_results: list) -> str: pass