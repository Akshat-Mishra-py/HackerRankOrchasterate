"""
Configuration and prompts for the support ticket resolution pipeline.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API")
# MODEL = "claude-3-5-sonnet-20241022"  # Fast, accurate Claude model
MODEL = "gemini-3.1-flash-lite-preview"  # Fast, accurate gemini model

# Chroma DB
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./chroma_db")
CHROMA_COLLECTION_NAME = "support_docs"

# File paths
DATA_DIR = "data"
SUPPORT_ISSUES_DIR = "support_issues"
OUTPUT_CSV = os.path.join(SUPPORT_ISSUES_DIR, "output.csv")
SAMPLE_CSV = os.path.join(SUPPORT_ISSUES_DIR, "sample_support_tickets.csv")
INPUT_CSV = os.path.join(SUPPORT_ISSUES_DIR, "support_tickets.csv")

# Retrieval settings
TOP_K_DOCS = 5
RETRIEVAL_METHOD = "chromadb"  # or "bm25"

# REASONING AGENT PROMPT
REASONING_PROMPT= """Analyze this support ticket and classify it.

Ticket: {ticket_text}

Return ONLY a JSON object with these exact fields:
{{
  "primary_domain": "claude" or "hackerrank" or "visa" or "none",
  "product_area": "brief category name",
  "request_type": "product_issue" or "feature_request" or "bug" or "invalid",
  "should_escalate": true or false,
  "keywords": ["keyword1", "keyword2"],
  "reasoning": "brief explanation"
}}

Be precise and use only the allowed values."""

# RESOLUTION AGENT PROMPT
RESOLUTION_PROMPT = """Provide a helpful answer to this support ticket using the documentation.

Ticket: {ticket_text}

Context: {context}

Return ONLY a JSON object:
{{
  "resolution": "your answer here",
  "source_doc": "source document name",
  "confidence": 0.8,
  "escalation_needed": false
}}

Be accurate and cite sources."""

# VALIDATION PROMPT
VALIDATION_PROMPT = """Evaluate this support resolution.

Ticket: {ticket_text}
Resolution: {resolution}
Sources: {sources}

Return ONLY a JSON object:
{{
  "quality_score": 0.8,
  "issues": ["any issues found"],
  "recommendation": "approve or escalate"
}}

Be critical but fair."""