import logging
from typing import List
from datetime import datetime
from src.models.base import Paper, ProcessingStatus
from src.core.database import SessionLocal
from src.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

class DeliveryAgent:
    def __init__(self):
        self.db = SessionLocal()
        self.tracking_base_url = "http://localhost:8000" # Default, should be configurable

    def generate_digest(self, papers: List[Paper]) -> str:
        """
        Generates HTML digest for the given papers.
        """
        if not papers:
            return "No new papers today."

        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }}
                .paper {{ border-bottom: 1px solid #eee; padding: 20px 0; }}
                .title {{ font-size: 1.2em; font-weight: bold; color: #2c3e50; }}
                .meta {{ color: #7f8c8d; font-size: 0.9em; margin-bottom: 10px; }}
                .summary {{ margin: 10px 0; line-height: 1.5; }}
                .key-learnings {{ background: #f9f9f9; padding: 15px; border-radius: 5px; margin-top: 10px; }}
                .score {{ display: inline-block; padding: 3px 8px; border-radius: 10px; font-size: 0.8em; font-weight: bold; }}
                .score-high {{ background: #d4edda; color: #155724; }}
                .score-med {{ background: #fff3cd; color: #856404; }}
                .score-low {{ background: #f8d7da; color: #721c24; }}
                .action {{ margin-top: 15px; }}
                .btn {{ display: inline-block; padding: 8px 15px; background: #007bff; color: white; text-decoration: none; border-radius: 4px; }}
            </style>
        </head>
        <body>
            <h1>Research Digest - {datetime.now().strftime('%Y-%m-%d')}</h1>
            <p>Here are {len(papers)} new papers for you.</p>
        """

        for paper in papers:
            # Determine score class
            score_class = "score-low"
            if paper.relevance_score >= 80:
                score_class = "score-high"
            elif paper.relevance_score >= 50:
                score_class = "score-med"
            
            # Create tracking link
            from urllib.parse import quote
            encoded_dest = quote(paper.url, safe='')
            track_url = f"{self.tracking_base_url}/track?paper_id={paper.id}&dest={encoded_dest}"
            
            # Format key learnings
            learnings_html = ""
            if paper.key_learnings:
                learnings_html = f"<div class='key-learnings'><strong>Key Learnings:</strong><br>{paper.key_learnings.replace(chr(10), '<br>')}</div>"

            html += f"""
            <div class="paper">
                <div class="title">
                    {paper.title} 
                    <span class="score {score_class}">{paper.relevance_score}</span>
                </div>
                <div class="meta">
                    Source: {paper.source} | Published: {paper.published_date.strftime('%Y-%m-%d')}
                </div>
                <div class="summary">
                    {paper.summary}
                </div>
                {learnings_html}
                <div class="action">
                    <a href="{track_url}" class="btn">Read Paper</a>
                </div>
            </div>
            """

        html += """
        </body>
        </html>
        """
        return html

    def run(self):
        # Get processed papers that haven't been sent (we don't have a 'sent' flag yet, 
        # so for now just get all processed papers from today or last 24h)
        # For demo, get top 5 processed papers
        
        papers = self.db.query(Paper).filter(
            Paper.status == ProcessingStatus.PROCESSED.value
        ).order_by(Paper.relevance_score.desc()).limit(5).all()
        
        digest = self.generate_digest(papers)
        
        # Save to file for preview
        output_path = "digest.html"
        with open(output_path, "w") as f:
            f.write(digest)
        
        logger.info(f"Digest generated at {output_path}")
        return output_path

    def send_email(self, html_content: str, subject: str = None):
        """
        Sends email digest using Gmail SMTP.
        """
        import smtplib
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        
        if not settings.SMTP_USER or not settings.SMTP_PASSWORD or not settings.RECIPIENT_EMAIL:
            logger.error("Email configuration missing. Check SMTP_USER, SMTP_PASSWORD, and RECIPIENT_EMAIL in .env")
            return False
        
        if subject is None:
            subject = f"Research Digest - {datetime.now().strftime('%Y-%m-%d')}"
        
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = settings.SMTP_USER
            msg['To'] = settings.RECIPIENT_EMAIL
            
            # Attach HTML content
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            # Connect to Gmail SMTP
            logger.info(f"Connecting to {settings.SMTP_HOST}:{settings.SMTP_PORT}...")
            server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)
            server.starttls()
            
            # Login
            logger.info(f"Logging in as {settings.SMTP_USER}...")
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            
            # Send email
            logger.info(f"Sending email to {settings.RECIPIENT_EMAIL}...")
            server.send_message(msg)
            server.quit()
            
            logger.info(f"✓ Email sent successfully to {settings.RECIPIENT_EMAIL}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False

    def run(self, send_email: bool = True):
        # Get processed papers that haven't been sent (we don't have a 'sent' flag yet, 
        # so for now just get all processed papers from today or last 24h)
        # For demo, get top 5 processed papers
        
        papers = self.db.query(Paper).filter(
            Paper.status == ProcessingStatus.PROCESSED.value
        ).order_by(Paper.relevance_score.desc()).limit(5).all()
        
        digest = self.generate_digest(papers)
        
        # Save to file for preview
        output_path = "digest.html"
        with open(output_path, "w") as f:
            f.write(digest)
        
        logger.info(f"Digest generated at {output_path}")
        
        # Send email if enabled
        if send_email:
            self.send_email(digest)
        
        return output_path
