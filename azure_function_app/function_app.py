import azure.functions as func
import json
import logging

from services.generation_service import GenerationService
from services.ingestion_pipeline import IngestionPipeline

from services.vector_store.azure_blob_vector_store import AzureBlobVectorStore
from services.embedding_service import EmbeddingService
from services.raw_storage.azure_blob_raw_storage import AzureBlobRawStorage


app = func.FunctionApp()

# Initialize only safe services
gen_service = GenerationService()
embedding_service = EmbeddingService()


# ----------------------------------------
# QUERY API
# ----------------------------------------
@app.route(route="query", methods=["GET", "POST"], auth_level=func.AuthLevel.ANONYMOUS)
def query(req: func.HttpRequest) -> func.HttpResponse:
    try:
        body = req.get_json()
        query_text = body.get("query")

        if not query_text:
            return func.HttpResponse(
                json.dumps({"error": "Missing 'query' field"}),
                status_code=400,
                mimetype="application/json"
            )

        # ✅ Lazy init (no startup crash)
        vector_store = AzureBlobVectorStore()

        query_embedding = embedding_service.generate_embeddings([query_text])[0]
        top_results = vector_store.search(query_embedding)

        result = gen_service.generate_response(query_text, top_results)

        return func.HttpResponse(
            result,
            status_code=200,
            mimetype="text/plain"
        )

    except Exception as e:
        logging.exception("Query failed")
        return func.HttpResponse(
            json.dumps({"error": str(e)}),
            status_code=500,
            mimetype="application/json"
        )


# ----------------------------------------
# INGEST API
# ----------------------------------------
@app.route(route="ingest", methods=["GET", "POST"], auth_level=func.AuthLevel.ANONYMOUS)
def ingest(req: func.HttpRequest) -> func.HttpResponse:
    try:
        # ✅ Lazy init BOTH services
        vector_store = AzureBlobVectorStore()
        raw_storage = AzureBlobRawStorage()

        ingestion_pipeline = IngestionPipeline(
            raw_storage=raw_storage,
            vector_store=vector_store,
            embedding_service=embedding_service
        )

        result = ingestion_pipeline.ingest_all_from_raw_storage()

        return func.HttpResponse(
            json.dumps(result, indent=2),
            status_code=200,
            mimetype="application/json"
        )

    except Exception as e:
        logging.exception("Ingestion failed")
        return func.HttpResponse(
            json.dumps({"error": str(e)}),
            status_code=500,
            mimetype="application/json"
        )