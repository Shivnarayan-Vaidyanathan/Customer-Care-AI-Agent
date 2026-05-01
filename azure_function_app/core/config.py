import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # --- Feature Flags for Service Switching ---
    # These flags determine which service class Dependency Injection will load
    RAW_STORAGE_TYPE = os.environ.get("RAW_STORAGE_TYPE", "AZURE_BLOB") 
    VECTOR_STORE_TYPE = os.environ.get("VECTOR_STORE_TYPE", "AZURE_BLOB_JSON") 
    HISTORY_STORE_TYPE = os.environ.get("HISTORY_STORE_TYPE", "AZURE_TABLE")
    EMBEDDING_TYPE = os.environ.get("EMBEDDING_TYPE", "LOCAL_MINILM") 
    GENERATION_TYPE = os.environ.get("GENERATION_TYPE", "MISTRAL") 

    # --- Connection Strings ---
    AZURE_STORAGE_CONNECTION_STRING = os.environ.get(
        "AZURE_STORAGE_CONNECTION_STRING", 
        "DefaultEndpointsProtocol=http;AccountName=devstoreaccount1;AccountKey=Eby8vdM02xNOcqFlqUwJPLlmEtlCDXJ1OUzFT50uSRZ6IFsuFq2UVErCz4I6tq/K1SZFPTOtr/KBHBeksoGMGw==;BlobEndpoint=http://127.0.0.1:10000/devstoreaccount1;TableEndpoint=http://127.0.0.1:10002/devstoreaccount1;"
    )
    
    # --- Storage Container & File Names ---
    LOCAL_FOLDER_PATH = os.environ.get("LOCAL_FOLDER_PATH", "./my_local_pdfs") # Default local folder path
    
    RAW_PDF_CONTAINER = "raw-pdf-documents"         # New container for raw PDFs
    VECTOR_INDEX_CONTAINER = "rag-vector-data"      # New container for embeddings
    VECTOR_INDEX_FILE = "vector_embeddings_index.json" # New JSON file name for the index
    HISTORY_TABLE_NAME = "TicketHistory"            # Unchanged table for history

    MISTRAL_API_KEY = os.environ.get("MISTRAL_API_KEY", "")

settings = Settings()