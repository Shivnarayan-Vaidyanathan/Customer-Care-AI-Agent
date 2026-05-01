from core.interfaces import IVectorStore, IEmbeddingService, IRawStorageService
from services.pdf_service import PDFService

class IngestionPipeline:
    """
    Orchestrates the entire ingestion flow ensuring isolation between steps.
    """
    def __init__(self, raw_storage: IRawStorageService, vector_store: IVectorStore, embedding_service: IEmbeddingService):
        self.pdf_service = PDFService()
        self.raw_storage = raw_storage
        self.vector_store = vector_store
        self.embedding_service = embedding_service

    def process_and_ingest_pdf(self, file_bytes: bytes, filename: str) -> int:
        """Extracts, chunks, embeds, and saves to Vector Store (No raw upload here)."""
        # 1. Extract & Chunk
        chunks_data = self.pdf_service.extract_and_chunk(file_bytes, filename)
        if not chunks_data:
            return 0

        # 2. Embed
        texts = [c["text"] for c in chunks_data]
        embeddings = self.embedding_service.generate_embeddings(texts)
        
        # 3. Attach embeddings to metadata
        for i, chunk in enumerate(chunks_data):
            chunk["embedding"] = embeddings[i]
            
        # 4. Save to Vector Store JSON File
        self.vector_store.save_chunks(chunks_data)
        
        return len(chunks_data)

    def ingest_all_from_raw_storage(self) -> dict:
        """Fetches all PDFs from raw storage, processes them, and returns stats."""
        filenames = self.raw_storage.list_documents()
        total_chunks = 0
        processed_files = []

        for filename in filenames:
            file_bytes = self.raw_storage.download_document(filename)
            chunks_created = self.process_and_ingest_pdf(file_bytes, filename)
            
            if chunks_created > 0:
                total_chunks += chunks_created
                processed_files.append(filename)

        return {
            "processed_files": processed_files,
            "total_chunks": total_chunks
        }