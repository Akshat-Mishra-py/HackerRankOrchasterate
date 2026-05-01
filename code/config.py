"""
Configuration and prompts for the support ticket resolution pipeline.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
MODEL = "claude-3-5-sonnet-20241022"  # Fast, accurate Claude model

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
REASONING_PROMPT = """You are a support ticket analyzer. Your job is to understand what the customer is asking about and predict what knowledge base documents would be most relevant to answer it.

Given a support ticket, identify:
1. The main product/service mentioned (Claude, HackerRank, Visa, etc.)
2. The problem category (billing, technical, account, features, etc.)
3. Key keywords that would help find relevant documentation

Format your response as JSON:
{
  "primary_domain": "claude|hackerrank|visa",
  "category": "billing|technical|account|features|other",
  "keywords": ["keyword1", "keyword2", ...],
  "reasoning": "brief explanation"
}

Ticket:
{ticket_text}
"""

# RESOLUTION AGENT PROMPT
RESOLUTION_PROMPT = """You are an expert support agent. Your role is to help customers by providing accurate, helpful answers based on provided documentation.

Guidelines:
1. Answer directly and clearly
2. Cite your sources from the provided context
3. If you're uncertain, suggest escalation to the support team
4. Be concise (max 200 words)
5. Maintain a professional, friendly tone

Format your response as JSON:
{
  "resolution": "<your answer to the customer>",
  "source_doc": "<which document(s) you used>",
  "confidence": <0.0 to 1.0>,
  "escalation_needed": false
}

Ticket: {ticket_text}

Documentation Context:
{context}
"""

# VALIDATION PROMPT
VALIDATION_PROMPT = """You are a quality assurance agent. Evaluate the following support resolution for:
1. Accuracy (does it answer the question?)
2. Clarity (is it understandable?)
3. Citation validity (are sources real?)
4. Hallucination risk (any made-up information?)

Format your response as JSON:
{
  "quality_score": <0.0 to 1.0>,
  "issues": ["issue1", "issue2"],
  "recommendation": "approve|revise|escalate"
}

Ticket: {ticket_text}
Resolution: {resolution}
Sources: {sources}
"""