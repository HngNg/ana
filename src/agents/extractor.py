import os
import requests
import logging
from typing import Optional
from pdfminer.high_level import extract_text
from langchain_core.documents import Document
from src.models.base import Paper, ProcessingStatus
from src.core.database import SessionLocal
from src.core.config import get_settings
from src.core.vector_store import get_vector_store
from langchain_text_splitters import RecursiveCharacterTextSplitter


logger = logging.getLogger(__name__)
settings = get_settings()

class ExtractorAgent:
    def __init__(self):
        self.db = SessionLocal()
        self.vector_store = get_vector_store()

    def download_pdf(self, paper: Paper) -> Optional[str]:
        """
        Downloads PDF from paper URL.
        Handles ArXiv and HuggingFace specific URL patterns.
        """
        try:
            url = paper.url
            # Convert ArXiv abstract URL to PDF URL
            if "arxiv.org/abs/" in url:
                url = url.replace("arxiv.org/abs/", "arxiv.org/pdf/") + ".pdf"
            elif "huggingface.co/papers/" in url:
                # HF papers usually link to ArXiv PDF or have a button.
                # The URL format is https://huggingface.co/papers/2512.04324
                # The ArXiv ID is the last part.
                arxiv_id = url.split("/")[-1]
                url = f"https://arxiv.org/pdf/{arxiv_id}.pdf"
            
            response = requests.get(url, stream=True)
            response.raise_for_status()
            
            # Create filename
            filename = f"{paper.id}_{os.path.basename(url)}"
            if not filename.endswith(".pdf"):
                filename += ".pdf"
                
            filepath = os.path.join(settings.PDF_DIR, filename)
            os.makedirs(settings.PDF_DIR, exist_ok=True)
            
            with open(filepath, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            return filepath
        except Exception as e:
            logger.error(f"Error downloading PDF for paper {paper.id}: {e}")
            return None

    def extract_text_from_pdf(self, filepath: str) -> str:
        """
        Extracts text from PDF file.
        """
        try:
            text = extract_text(filepath)
            return text
        except Exception as e:
            logger.error(f"Error extracting text from {filepath}: {e}")
            return ""

    def process_paper(self, paper_id: int):
        """
        Full processing pipeline for a single paper.
        """
        paper = self.db.query(Paper).filter(Paper.id == paper_id).first()
        if not paper:
            logger.error(f"Paper {paper_id} not found.")
            return

        try:
            # 1. Download
            logger.info(f"Downloading paper {paper.id}...")
            filepath = self.download_pdf(paper)
            if not filepath:
                paper.status = ProcessingStatus.FAILED.value
                paper.error_message = "Download failed"
                self.db.commit()
                return
            
            paper.local_pdf_path = filepath
            paper.status = ProcessingStatus.DOWNLOADED.value
            self.db.commit()

            # 2. Extract Text
            logger.info(f"Extracting text for paper {paper.id}...")
            text = self.extract_text_from_pdf(filepath)
            if not text:
                paper.status = ProcessingStatus.FAILED.value
                paper.error_message = "Text extraction failed"
                self.db.commit()
                return

            # 3. Embed & Store
            # DISABLED FOR TESTING - uncomment below to enable embedding
            logger.info(f"Skipping embedding for paper {paper.id} (disabled for testing)")
            
            # logger.info(f"Embedding paper {paper.id}...")
            # # Split text into chunks if necessary, but for now we store the whole text 
            # # or large chunks. Chroma/LangChain handles splitting usually if using a loader,
            # # but here we have raw text.
            # 
            # # Simple chunking
            # # Increased chunk size to 4000 to reduce number of API calls (Gemini embedding supports 2048 tokens ~ 8000 chars)
            # text_splitter = RecursiveCharacterTextSplitter(chunk_size=4000, chunk_overlap=500)
            # docs = text_splitter.create_documents([text], metadatas=[{"paper_id": paper.id, "title": paper.title, "source": paper.source}])
            # 
            # from src.core.rate_limit import GEMINI_RATE_LIMITER
            # 
            # # Batch the documents to respect rate limits
            # # Gemini Free Tier is strict. Let's do small batches.
            # batch_size = 1
            # total_docs = len(docs)
            # logger.info(f"Embedding {total_docs} chunks in batches of {batch_size}...")
            # 
            # import time
            # 
            # for i in range(0, total_docs, batch_size):
            #     batch = docs[i : i + batch_size]
            #     
            #     # Retry logic
            #     max_retries = 3
            #     for attempt in range(max_retries):
            #         try:
            #             GEMINI_RATE_LIMITER.acquire()
            #             self.vector_store.add_documents(batch)
            #             logger.info(f"Embedded batch {i//batch_size + 1}/{(total_docs + batch_size - 1)//batch_size}")
            #             break
            #         except Exception as e:
            #             logger.warning(f"Batch {i} failed (attempt {attempt+1}/{max_retries}): {e}")
            #             if attempt == max_retries - 1:
            #                 raise e
            #             time.sleep(5 * (attempt + 1)) # Exponential backoff
            
            paper.status = ProcessingStatus.PROCESSED.value
            self.db.commit()
            logger.info(f"Successfully processed paper {paper.id}")

        except Exception as e:
            logger.error(f"Error processing paper {paper.id}: {e}")
            paper.status = ProcessingStatus.FAILED.value
            paper.error_message = str(e)
            self.db.commit()

    def run_batch(self):
        """
        Process all pending papers.
        """
        pending_papers = self.db.query(Paper).filter(Paper.status == ProcessingStatus.PENDING.value).all()
        logger.info(f"Found {len(pending_papers)} pending papers.")
        
        for paper in pending_papers:
            self.process_paper(paper.id)
