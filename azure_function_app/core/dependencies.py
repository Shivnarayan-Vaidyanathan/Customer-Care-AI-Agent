# from core.config import settings
# from core.interfaces import IVectorStore, IHistoryStore, IEmbeddingService, IGenerationService, IRawStorageService

# # Import Concrete Implementations
# from services.raw_storage.azure_blob_raw_storage import AzureBlobRawStorage
# from services.vector_store.azure_blob_vector_store import AzureBlobVectorStore
# from services.history_store.azure_table_history import AzureTableHistoryStore
# from services.embedding_service import EmbeddingService # Utilizing your existing logic
# from services.generation_service import GenerationService # Utilizing your existing Mistral logic
# from services.ingestion_pipeline import IngestionPipeline

# # ==========================================
# # Factory Functions (Dependency Injection)
# # ==========================================
# def get_raw_storage() -> IRawStorageService:
#     if settings.RAW_STORAGE_TYPE == "AZURE_BLOB":
#         return AzureBlobRawStorage()
#     return AzureBlobRawStorage()

# def get_vector_store() -> IVectorStore:
#     if settings.VECTOR_STORE_TYPE == "AZURE_BLOB_JSON":
#         return AzureBlobVectorStore()
#     return AzureBlobVectorStore()

# def get_history_store() -> IHistoryStore:
#     if settings.HISTORY_STORE_TYPE == "AZURE_TABLE":
#         return AzureTableHistoryStore()
#     return AzureTableHistoryStore()

# def get_embedding_service() -> IEmbeddingService:
#     if settings.EMBEDDING_TYPE == "LOCAL_MINILM":
#         return EmbeddingService()
#     return EmbeddingService()

# def get_generation_service() -> IGenerationService:
#     if settings.GENERATION_TYPE == "MISTRAL":
#         return GenerationService()
#     return GenerationService()

# def get_ingestion_pipeline() -> IngestionPipeline:
#     return IngestionPipeline(get_raw_storage(), get_vector_store(), get_embedding_service())



from functools import lru_cache
from core.config import settings
from core.interfaces import IVectorStore, IHistoryStore, IEmbeddingService, IGenerationService, IRawStorageService

# Import Concrete Implementations
from services.raw_storage.azure_blob_raw_storage import AzureBlobRawStorage
from services.vector_store.azure_blob_vector_store import AzureBlobVectorStore
from services.history_store.azure_table_history import AzureTableHistoryStore
from services.embedding_service import EmbeddingService 
from services.generation_service import GenerationService 
from services.ingestion_pipeline import IngestionPipeline

# ==========================================
# Factory Functions (Dependency Injection)
# USING @lru_cache TO CREATE SINGLETONS!
# ==========================================

@lru_cache(maxsize=1)
def get_raw_storage() -> IRawStorageService:
    if settings.RAW_STORAGE_TYPE == "AZURE_BLOB":
        return AzureBlobRawStorage()
    return AzureBlobRawStorage()

@lru_cache(maxsize=1)
def get_vector_store() -> IVectorStore:
    if settings.VECTOR_STORE_TYPE == "AZURE_BLOB_JSON":
        return AzureBlobVectorStore()
    return AzureBlobVectorStore()

@lru_cache(maxsize=1)
def get_history_store() -> IHistoryStore:
    if settings.HISTORY_STORE_TYPE == "AZURE_TABLE":
        return AzureTableHistoryStore()
    return AzureTableHistoryStore()

@lru_cache(maxsize=1)
def get_embedding_service() -> IEmbeddingService:
    if settings.EMBEDDING_TYPE == "LOCAL_MINILM":
        return EmbeddingService()
    return EmbeddingService()

@lru_cache(maxsize=1)
def get_generation_service() -> IGenerationService:
    if settings.GENERATION_TYPE == "MISTRAL":
        return GenerationService()
    return GenerationService()

def get_ingestion_pipeline() -> IngestionPipeline:
    # We don't need to cache the pipeline itself, just its dependencies
    return IngestionPipeline(get_raw_storage(), get_vector_store(), get_embedding_service())