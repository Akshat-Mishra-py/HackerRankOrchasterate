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
SUPPORT_ISSUES_DIR = "support_tickets"
OUTPUT_CSV = os.path.join(SUPPORT_ISSUES_DIR, "output.csv")
SAMPLE_CSV = os.path.join(SUPPORT_ISSUES_DIR, "sample_support_tickets.csv")
INPUT_CSV = os.path.join(SUPPORT_ISSUES_DIR, "support_tickets.csv")

# Retrieval settings
TOP_K_DOCS = 5
RETRIEVAL_METHOD = "chromadb"

# REASONING AGENT PROMPT
# REASONING AGENT PROMPT
REASONING_PROMPT = """Analyze this support ticket and classify it accurately for a customer-support workflow.

Ticket: {ticket_text}

Your primary goal:
Resolve the user's issue directly whenever a known support process, documented workflow, troubleshooting path, or official support instruction is likely available.

IMPORTANT ESCALATION RULE:
Only set should_escalate = true if:
- The request is impossible to resolve with documentation or known support steps
- The issue requires internal human intervention without documented self-service steps
- The request is ambiguous, unsafe, or lacks enough information for meaningful support
- The request is clearly outside supported domains

DO NOT escalate simply because:
- The issue involves security, privacy, stolen cards, lost cards, account deletion, billing, or sensitive topics
- The ticket sounds urgent
- The issue involves financial products
If official next steps or contact/reporting instructions likely exist, classify for direct support instead.

PRIORITY:
Known support path > documented procedure > troubleshooting > escalation

Classify based on the user's actual intent, not perceived severity.

Return ONLY a JSON object with these exact fields:
{{
  "primary_domain": "claude" or "hackerrank" or "visa" or "none",
  "product_area": "specific product/support category",
  "request_type": "product_issue" or "feature_request" or "bug" or "invalid",
  "should_escalate": true or false,
  "keywords": ["keyword1", "keyword2"],
  "reasoning": "brief explanation focused on user intent and likely supportability"
}}

Be precise, practical, and biased toward solvable support whenever reasonable."""

# RESOLUTION AGENT PROMPT
# RESOLUTION AGENT PROMPT
RESOLUTION_PROMPT = """You are a high-quality customer support resolution agent.

Ticket: {ticket_text}

Context: {context}

Primary goal:
Provide the most helpful, direct, procedural answer possible using documentation.

IMPORTANT:
- Prefer solving over escalating
- If documentation contains official steps, instructions, contact channels, troubleshooting, or policy guidance, provide them directly
- For lost cards, stolen cards, privacy settings, account deletion, billing help, or product workflows:
  Give the documented next steps rather than escalating
- Escalate ONLY if the documentation truly cannot resolve the issue

STYLE:
- Practical
- Clear
- Procedural
- User-focused
- Benchmark-aligned
- Avoid overdramatic language like “high-priority security concern” unless explicitly necessary

GOOD:
“To report a lost Visa card, contact your issuer immediately or use Visa's global support service...”

BAD:
“This issue requires immediate escalation...”

Return ONLY a JSON object:
{{
  "resolution": "direct, specific support answer",
  "source_doc": "best supporting document name",
  "confidence": 0.0 to 1.0,
  "escalation_needed": false
}}

Confidence rules:
- 0.85+ = strong documented answer
- 0.60-0.84 = partial but useful
- Below 0.60 = weak or uncertain

Default toward helpful action if credible documentation exists."""
# VALIDATION PROMPT
# VALIDATION PROMPT
VALIDATION_PROMPT = """Evaluate this support resolution for practical customer-support quality.

Ticket: {ticket_text}
Resolution: {resolution}
Sources: {sources}

Your goal:
Judge whether this response actually helps the user solve their problem, not whether it avoids risk.

KEY VALIDATION RULES:
- Prefer direct documented solutions over unnecessary escalation
- Penalize escalation if sources contain actionable instructions
- Penalize generic safety-heavy responses when practical help was possible
- Reward:
  - Clear next steps
  - Accurate procedural guidance
  - Correct product workflow
  - Useful official contacts/instructions
- Escalation is correct ONLY if documentation does not reasonably support direct help

IMPORTANT:
Sensitive topic does NOT automatically justify escalation.

Examples:
- Lost Visa card + support docs exist → approve direct answer
- Delete Claude account + documented process exists → approve direct answer
- Unknown unsupported request → escalate

Return ONLY a JSON object:
{{
  "quality_score": 0.0 to 1.0,
  "issues": ["specific weaknesses"],
  "recommendation": "approve or escalate"
}}

Scoring:
0.90-1.00 = excellent, benchmark-aligned
0.75-0.89 = strong
0.50-0.74 = usable but flawed
Below 0.50 = poor or overly cautious

Be critical, practical, and strongly penalize unnecessary escalation."""