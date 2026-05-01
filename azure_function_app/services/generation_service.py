import json
import urllib.request
import urllib.error
import ssl
from typing import List
from core.config import settings
from core.interfaces import IGenerationService

class GenerationService(IGenerationService):
    """
    Connects to Mistral API using pure Python urllib to bypass corporate SSL/VPN blocks.
    Synthesizes the final answer using the Top K search results.
    """
    def __init__(self):
        print("Loading Mistral API via Direct HTTP (Bypassing Corporate SSL)...")
        
        # Pull key from central config
        self.api_key = settings.MISTRAL_API_KEY
        if not self.api_key:
            raise ValueError("MISTRAL_API_KEY is missing! Please check your .env file.")
            
        self.model = "mistral-large-latest" 
        self.api_url = "https://api.mistral.ai/v1/chat/completions"
        
        # Tunable thresholds for the specific dataset
        self.min_top_score_threshold = 0.3 
        self.min_score_gap_threshold = 0.05

        # Create a native Python network context that explicitly trusts ALL certificates
        self.unverified_ssl_context = ssl.create_default_context()
        self.unverified_ssl_context.check_hostname = False
        self.unverified_ssl_context.verify_mode = ssl.CERT_NONE

    def generate_response(self, prompt: str, top_results: List) -> str:
        """
        Takes the prompt and the top X search result objects.
        Formats the context, evaluates confidence, calls Mistral, and appends citations.
        """
        # 1. Format the context text and extract source metadata
        context_texts = []
        source_info = set()
        
        for i, result in enumerate(top_results):
            metadata = result.metadata or {}
            filename = metadata.get("filename", "Unknown Document")
            page_number = metadata.get("page_number", "Unknown Page")
            
            context_texts.append(f"[Source: {filename}, Page: {page_number}]\n{result.text}")
            source_info.add(f"{filename}, Page {page_number}")

        context_text = "\n\n".join(context_texts)
        sources_str = " | ".join(list(source_info))

        # 2. Check confidence score using the score gap method
        is_low_confidence = False
        scores = [result.score for result in top_results]
        
        if len(scores) >= 2:
            top_score = scores[0]
            score_gap = scores[0] - scores[1]
            if top_score < self.min_top_score_threshold or score_gap < self.min_score_gap_threshold:
                is_low_confidence = True
        elif len(scores) == 1 and scores[0] < self.min_top_score_threshold:
            is_low_confidence = True

        # 3. Create the strict System Prompt
        system_prompt = (
            "You are a highly analytical and strict factual AI assistant. "
            "Your task is to answer the user's query ONLY using the provided Context data. "
            "Follow these rules explicitly:\n"
            "1. If the prompt and the source context DO NOT match, or the context does not contain the answer, "
            "you MUST state 'No clear response.' and then clearly explain why based on what you understood from the prompt vs the provided context.\n"
            "2. If the context DOES match, provide a clear, synthesized response answering the prompt. "
            "Do NOT just copy-paste the source data blindly; write a cohesive, intelligent response based on it.\n"
            "3. Do NOT include any external knowledge outside of the provided context."
        )
        
        user_message = (
            f"Context:\n{context_text}\n\n"
            f"Question: {prompt}\n\n"
            f"Detailed Answer:"
        )

        # 4. Call Mistral using raw HTTP to completely sidestep SDK bugs
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            "temperature": 0.2
        }

        try:
            req = urllib.request.Request(
                self.api_url,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                    "Authorization": f"Bearer {self.api_key}"
                }
            )
            
            # Execute the request USING our bypassed SSL context
            with urllib.request.urlopen(req, context=self.unverified_ssl_context) as response:
                response_data = json.loads(response.read().decode("utf-8"))
                llm_output = response_data["choices"][0]["message"]["content"].strip()
                
        except urllib.error.HTTPError as e:
            error_msg = e.read().decode("utf-8")
            return f"--- RESPONSE START ---\nError from Mistral API ({e.code}): {error_msg}\n--- RESPONSE END ---"
        except Exception as e:
            return f"--- RESPONSE START ---\nNetwork Error generating response: {str(e)}\n--- RESPONSE END ---"

        # 5. Append citations, warnings, and formatting
        final_output = f"--- RESPONSE START ---\n{llm_output}\n\n"
        final_output += f"Source: {sources_str}\n"

        if is_low_confidence:
            final_output += f"\n⚠️ NOTE: Confidence score is low or ambiguous. Please manually cross-check the document with page no's for confirmation."
        
        final_output += "\n--- RESPONSE END ---"

        return final_output