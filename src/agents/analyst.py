import logging
from typing import List, Dict
from langchain_core.prompts import PromptTemplate
from langchain_core.documents import Document
from pdfminer.high_level import extract_text
from src.models.base import Paper, ProcessingStatus
from src.core.database import SessionLocal
from src.core.llm import get_llm
from src.core.vector_store import get_vector_store
from src.core.rate_limit import GEMINI_RATE_LIMITER

logger = logging.getLogger(__name__)
logging.getLogger("pdfminer").setLevel(logging.ERROR)

SUMMARY_PROMPT = """
You are an expert research assistant helping an AI engineer who specializes in:
- **Large Language Models (LLMs)**: Training, inference, fine-tuning, prompt engineering, RAG systems
- **Model Optimization**: Quantization, pruning, distillation, efficient architectures, performance optimization
- **Fraud Detection**: Anomaly detection, pattern recognition, ML for security applications

Analyze the following academic paper and provide a structured summary.

Title: {title}
Source: {source}

Context from similar papers (RAG):
{context}

Paper Content:
{content}

---
Please provide:
1. A concise **Summary** (2-3 sentences).
2. **Key Learnings** (bullet points, focus on actionable insights).
3. **Why this matters** (Connect to LLMs, model optimization, or fraud detection if relevant).
4. **Relevance Score** (0-100) based on how valuable this is for someone working on:
   - LLMs and language model applications 
   - Model optimization and efficiency 
   - Fraud detection and security ML 
   - General ML/AI engineering value

Score HIGH (80-100) if the paper directly addresses any of these topics with novel methods or insights.
Score MEDIUM (40-79) if tangentially related or provides useful background.
Score LOW (0-39) if outside these areas or purely theoretical without practical application.

Output format:
Summary: ...
Key Learnings:
- ...
Why this matters: ...
Relevance Score: ...
"""

class AnalystAgent:
    def __init__(self):
        self.db = SessionLocal()
        self.llm = get_llm(temperature=0.2)
        self.vector_store = get_vector_store()

    def get_similar_papers(self, query: str, k: int = 3) -> List[Document]:
        """
        Retrieve similar papers from vector store.
        """
        try:
            docs = self.vector_store.similarity_search(query, k=k)
            return docs
        except Exception as e:
            logger.error(f"Error retrieving similar papers: {e}")
            return []

    def analyze_paper(self, paper_id: int):
        """
        Generates summary and insights for a paper.
        """
        paper = self.db.query(Paper).filter(Paper.id == paper_id).first()
        if not paper:
            logger.error(f"Paper {paper_id} not found.")
            return

        if not paper.local_pdf_path:
            logger.warning(f"Paper {paper.id} has no local PDF.")
            return

        try:
            logger.info(f"Analyzing paper {paper.id}...")
            
            # 1. Extract text (again)
            text = extract_text(paper.local_pdf_path)
            if not text:
                logger.error(f"Could not extract text from {paper.local_pdf_path}")
                return
            
            # Truncate text to fit context window if necessary (Gemini Flash has 1M context, so usually fine)
            # But let's be safe and take first 50k chars for now if it's huge
            truncated_text = text[:100000] 

            # 2. RAG: Find related papers
            # Use title + abstract (first 1000 chars) as query
            query = f"{paper.title}\n{text[:1000]}"
            similar_docs = self.get_similar_papers(query)
            
            context = "\n\n".join([f"- {d.metadata.get('title', 'Unknown')}: {d.page_content[:200]}..." for d in similar_docs])
            
            # 3. Generate Summary
            prompt = PromptTemplate.from_template(SUMMARY_PROMPT)
            chain = prompt | self.llm
            
            response = chain.invoke({
                "title": paper.title,
                "source": paper.source,
                "context": context,
                "content": truncated_text
            })
            
            result = response.content
            
            # 4. Parse Result (Simple parsing)
            # We expect the LLM to follow the format.
            
            summary = ""
            key_learnings = ""
            relevance_score = 0
            
            lines = result.split("\n")
            current_section = None
            
            for line in lines:
                line = line.strip()
                if line.startswith("Summary:"):
                    current_section = "summary"
                    summary = line.replace("Summary:", "").strip()
                elif line.startswith("Key Learnings:"):
                    current_section = "key_learnings"
                elif line.startswith("Why this matters:"):
                    current_section = "why"
                    # We can append this to summary or key learnings
                    key_learnings += "\n\nWhy this matters:\n" + line.replace("Why this matters:", "").strip()
                elif line.startswith("Relevance Score:"):
                    try:
                        score_str = line.replace("Relevance Score:", "").strip()
                        relevance_score = int(float(score_str))
                    except:
                        pass
                elif current_section == "summary":
                    summary += " " + line
                elif current_section == "key_learnings":
                    key_learnings += "\n" + line
                elif current_section == "why":
                    key_learnings += " " + line

            # Update DB
            paper.summary = summary.strip()
            paper.key_learnings = key_learnings.strip()
            paper.relevance_score = relevance_score
            paper.status = ProcessingStatus.PROCESSED.value # It was already processed by Extractor, but this confirms Analysis
            
            self.db.commit()
            logger.info(f"Analyzed paper {paper.id}. Score: {relevance_score}")

        except Exception as e:
            logger.error(f"Error analyzing paper {paper.id}: {e}")
            self.db.rollback()

    def run_batch(self):
        # Process papers that are DOWNLOADED or PROCESSED (by Extractor) but have no summary
        papers = self.db.query(Paper).filter(
            Paper.status.in_([ProcessingStatus.DOWNLOADED.value, ProcessingStatus.PROCESSED.value]),
            Paper.summary == None
        ).all()
        
        logger.info(f"Found {len(papers)} papers to analyze.")

        for paper in papers:
            GEMINI_RATE_LIMITER.acquire()
            self.analyze_paper(paper.id)
