import os
from azure.storage.blob import BlobServiceClient
from core.config import settings
from core.interfaces import IRawStorageService

class AzureBlobRawStorage(IRawStorageService):
    """
    Handles saving the raw PDF files into Azure Blob Storage.
    In the future, you can swap this class out for a 'SharepointRawStorage' class
    without changing the rest of the application.
    """
    def __init__(self):
        self.blob_service_client = BlobServiceClient.from_connection_string(settings.AZURE_STORAGE_CONNECTION_STRING)
        self.container_name = settings.RAW_PDF_CONTAINER
        self._ensure_container()

    def _ensure_container(self):
        """Ensures the container for raw PDFs exists."""
        container_client = self.blob_service_client.get_container_client(self.container_name)
        if not container_client.exists():
            container_client.create_container()

    def upload_document(self, filename: str, file_bytes: bytes) -> str:
        """Uploads the PDF to the Azure Blob Container."""
        blob_client = self.blob_service_client.get_blob_client(container=self.container_name, blob=filename)
        # max_concurrency=1 prevents Azurite connection dropping issues
        blob_client.upload_blob(file_bytes, overwrite=True, max_concurrency=1)
        return f"{self.container_name}/{filename}"

    def download_document(self, filename: str) -> bytes:
        """Retrieves raw PDF bytes if needed in the future."""
        blob_client = self.blob_service_client.get_blob_client(container=self.container_name, blob=filename)
        return blob_client.download_blob(max_concurrency=1).readall()

    def list_documents(self) -> list[str]:
        """Lists all PDF blobs currently in the raw PDF container."""
        container_client = self.blob_service_client.get_container_client(self.container_name)
        return [blob.name for blob in container_client.list_blobs() if blob.name.lower().endswith('.pdf')]