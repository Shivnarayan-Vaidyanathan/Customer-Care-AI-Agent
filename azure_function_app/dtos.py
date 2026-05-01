# from pydantic import BaseModel
# from typing import List, Dict, Any

# class SearchRequest(BaseModel):
#     prompt: str
#     top_k: int = 5

# # NEW: A specific request object for generation that ONLY asks for the prompt
# class GenerateRequest(BaseModel):
#     prompt: str

# class SearchResultItem(BaseModel):
#     text: str
#     metadata: Dict[str, Any]
#     score: float

# class SearchResponse(BaseModel):
#     query: str
#     results: List[SearchResultItem]

# class QueryGenerationResponse(BaseModel):
#     query: str
#     generated_answer: str
#     sources: List[SearchResultItem]

# class IngestionResponse(BaseModel):
#     filename: str
#     chunks_created: int
#     message: str

# from pydantic import BaseModel
# from typing import List, Dict, Any
# from typing import Optional


# class SearchRequest(BaseModel):
#     prompt: str
#     top_k: int = 5

# class GenerateRequest(BaseModel):
#     prompt: str

# # NEW: Request DTO for the ticket-based query
# class GenerateTicketRequest(BaseModel):
#     ticketid: str
#     prompt: str

# class SearchResultItem(BaseModel):
#     text: str
#     metadata: Dict[str, Any]
#     score: float

# class SearchResponse(BaseModel):
#     query: str
#     results: List[SearchResultItem]

# class QueryGenerationResponse(BaseModel):
#     query: str
#     generated_answer: str
#     sources: List[SearchResultItem]

# # NEW: Response DTO for the ticket-based query
# class GenerateTicketResponse(BaseModel):
#     ticketid: str
#     query: str
#     generated_answer: str
#     # sources: List[SearchResultItem]

# class SearchHistoryRequest(BaseModel):
#     ticketid: Optional[str] = None
#     keyword: Optional[str] = None

# class IngestionResponse(BaseModel):
#     filename: str
#     chunks_created: int
#     message: str

# class TicketHistoryItem(BaseModel):
#     ticketid: str
#     prompt: str
#     response: str
#     feedback: str

# # NEW: DTOs for updating feedback
# class UpdateFeedbackRequest(BaseModel):
#     ai_response: str
#     feedback: str

# class UpdateFeedbackResponse(BaseModel):
#     message: str




from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class SearchRequest(BaseModel):
    prompt: str
    top_k: int = 5

class GenerateRequest(BaseModel):
    prompt: str

class GenerateTicketRequest(BaseModel):
    ticketid: str
    prompt: str

# NEW: DTO for the search history API
class SearchHistoryRequest(BaseModel):
    ticketid: Optional[str] = None
    keyword: Optional[str] = None

class SearchResultItem(BaseModel):
    text: str
    metadata: Dict[str, Any]
    score: float

class SearchResponse(BaseModel):
    query: str
    results: List[SearchResultItem]

class QueryGenerationResponse(BaseModel):
    query: str
    generated_answer: str
    sources: List[SearchResultItem]

class GenerateTicketResponse(BaseModel):
    ticketid: str
    query: str
    generated_answer: str
    sources: List[SearchResultItem]

class IngestionResponse(BaseModel):
    filename: str
    chunks_created: int
    message: str

class TicketHistoryItem(BaseModel):
    ticketid: str
    prompt: str
    response: str
    feedback: str

# NEW: DTOs for updating feedback
class UpdateFeedbackRequest(BaseModel):
    ai_response: str
    feedback: str

class UpdateFeedbackResponse(BaseModel):
    message: str