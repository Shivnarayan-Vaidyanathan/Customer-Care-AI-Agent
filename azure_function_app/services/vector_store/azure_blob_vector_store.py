import json
import uuid
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from azure.storage.blob import BlobServiceClient
from azure.core.exceptions import ResourceNotFoundError
from core.config import settings
from core.interfaces import IVectorStore
from dtos import SearchResultItem

class AzureBlobVectorStore(IVectorStore):
    """
    Handles saving embeddings to a JSON file and performing Cosine Similarity Search.
    Uses the new container ('rag-vector-data') and file ('vector_embeddings_index.json').
    """
    def __init__(self):
        self.blob_service_client = BlobServiceClient.from_connection_string(settings.AZURE_STORAGE_CONNECTION_STRING)
        self.container_name = settings.VECTOR_INDEX_CONTAINER
        self.index_file = settings.VECTOR_INDEX_FILE
        self._ensure_container()

    def _ensure_container(self):
        container_client = self.blob_service_client.get_container_client(self.container_name)
        if not container_client.exists():
            container_client.create_container()

    def _load_index(self) -> list:
        blob_client = self.blob_service_client.get_blob_client(container=self.container_name, blob=self.index_file)
        try:
            download_stream = blob_client.download_blob(max_concurrency=1)
            return json.loads(download_stream.readall())
        except ResourceNotFoundError:
            return []
        except Exception as e:
            print(f"[ERROR] Failed to load index: {e}")
            return []

    def save_chunks(self, chunks_data: list, index_name: str = None):
        """Appends new chunks to the JSON index file."""
        # Fallback to config file name if none is provided
        target_index = index_name if index_name else self.index_file
        existing_index = self._load_index()
        
        for item in chunks_data:
            item["id"] = str(uuid.uuid4())
            existing_index.append(item)
            
        blob_client = self.blob_service_client.get_blob_client(container=self.container_name, blob=target_index)
        blob_client.upload_blob(json.dumps(existing_index), overwrite=True, max_concurrency=1)

    def search(self, query_embedding: list[float], top_k: int = 5) -> list[SearchResultItem]:
        """Manually performs Cosine Similarity using exact previous logic."""
        index_data = self._load_index()
        if not index_data:
            return []

        stored_embeddings = [item['embedding'] for item in index_data]
        query_vector = np.array([query_embedding])
        dataset_vectors = np.array(stored_embeddings)
        
        similarities = cosine_similarity(query_vector, dataset_vectors)[0]
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            best_match = index_data[idx]
            results.append(SearchResultItem(
                text=best_match["text"],
                metadata=best_match["metadata"],
                score=float(similarities[idx])
            ))
            
        return results