from typing import List
from sentence_transformers import SentenceTransformer
from core.interfaces import IEmbeddingService

class EmbeddingService(IEmbeddingService):
    """
    Local Embedding Service using HuggingFace's sentence-transformers.
    Generates vector representations for text chunks and queries.
    """
    def __init__(self):
        # all-MiniLM-L6-v2 is extremely fast and lightweight for local testing.
        self.model_name = "all-MiniLM-L6-v2"
        print(f"Loading embedding model: {self.model_name}...")
        self.model = SentenceTransformer(self.model_name)

    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generates embeddings for a batch of text chunks."""
        # Convert numpy arrays to lists for JSON serialization later
        embeddings = self.model.encode(texts)
        return embeddings.tolist()

    def generate_single_embedding(self, text: str) -> List[float]:
        """Generates an embedding for a single prompt/query."""
        return self.model.encode(text).tolist()