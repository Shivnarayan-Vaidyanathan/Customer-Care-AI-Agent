import fitz  # PyMuPDF
import tempfile
import os
from typing import List, Dict, Any
from langchain_text_splitters import RecursiveCharacterTextSplitter

class PDFService:
    """
    Handles extracting text from PDF bytes and splitting it into optimal 
    chunk sizes while maintaining metadata like page numbers.
    """
    def __init__(self):
        # Configure chunk size and overlap to keep context intact
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", ".", " ", ""]
        )

    def extract_and_chunk(self, file_bytes: bytes, filename: str) -> List[Dict[str, Any]]:
        """
        Extracts text page by page to attach the page number metadata, 
        then splits the text into smaller chunks.
        """
        chunks_data = []
        
        # Save bytes to a temporary file for PyMuPDF to read
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(file_bytes)
            tmp_path = tmp.name

        try:
            doc = fitz.open(tmp_path)
            
            # Iterate through each page to capture the page number
            for page_num, page in enumerate(doc):
                text = page.get_text("text")
                if not text.strip():
                    continue
                
                # Split the text of this specific page into chunks
                page_chunks = self.text_splitter.split_text(text)
                
                for chunk in page_chunks:
                    chunks_data.append({
                        "text": chunk,
                        "metadata": {
                            "filename": filename,
                            "page_number": page_num + 1  # 1-indexed page numbers
                        }
                    })
            doc.close()
        finally:
            os.remove(tmp_path)
            
        return chunks_data