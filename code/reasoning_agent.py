"""
Reasoning Agent: Analyzes support tickets and determines what documents to retrieve.
Lightweight decision engine to guide retrieval strategy.
"""
import json
import re
from typing import Dict, Any, Optional
from anthropic import Anthropic
from langchain_google_genai import ChatGoogleGenerativeAI
from types import SimpleNamespace

from config import ANTHROPIC_API_KEY, MODEL, REASONING_PROMPT, GEMINI_API_KEY

class ReasoningAgent:
    """Analyzes tickets to determine retrieval strategy."""
    
    def __init__(self):
        # self.client = Anthropic(api_key=ANTHROPIC_API_KEY)
        self.model = MODEL
        self.client = ChatGoogleGenerativeAI(google_api_key= GEMINI_API_KEY,model = self.model)

    
    def analyze_ticket(self, ticket_text: str) -> Dict[str, Any]:
        """
        Analyze a ticket and determine:
        - Primary domain (claude, hackerrank, visa, none)
        - Product area (specific category)
        - Request type (product_issue, feature_request, bug, invalid)
        - Should escalate (boolean)
        - Keywords for retrieval
        
        Returns structured analysis.
        """
        prompt = REASONING_PROMPT.format(ticket_text=ticket_text)
        
        try:
            '''
            response = self.client.messages.create(
                model=self.model,
                max_tokens=500,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )'''
            response = text = self.client.invoke(prompt)

            text = response.content[0]["text"] #type:ignore
            
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                try:
                    analysis = json.loads(json_match.group())
                    return analysis
                except json.JSONDecodeError:
                    # Try to clean up common issues
                    cleaned = json_match.group().replace('\n', '').replace('\t', '')
                    try:
                        analysis = json.loads(cleaned)
                        return analysis
                    except:
                        pass
            # If all JSON parsing fails, use fallback
            return self._parse_fallback(ticket_text)
        
        except Exception as e:
            print(f"[ERR] Reasoning agent error: {e}")
            return self._parse_fallback(ticket_text)
    
    def _parse_fallback(self, ticket_text: str) -> Dict[str, Any]:
        """Fallback keyword-based analysis."""
        ticket_lower = ticket_text.lower()
        
        # Determine domain
        if any(word in ticket_lower for word in ["claude", "bedrock", "anthropic"]):
            domain = "claude"
            product_area = "Claude AI Platform"
        elif any(word in ticket_lower for word in ["hackerrank", "interview", "test", "contest"]):
            domain = "hackerrank"
            product_area = "HackerRank Platform"
        elif any(word in ticket_lower for word in ["visa", "payment", "card"]):
            domain = "visa"
            product_area = "Visa Services"
        else:
            domain = "none"
            product_area = "General Support"
        
        # Determine request type
        if any(word in ticket_lower for word in ["bug", "error", "not working", "crash", "issue", "problem"]):
            request_type = "bug"
        elif any(word in ticket_lower for word in ["feature", "request", "add", "suggest", "improve"]):
            request_type = "feature_request"
        elif any(word in ticket_lower for word in ["billing", "payment", "cost", "price", "charge", "refund"]):
            request_type = "product_issue"
        else:
            request_type = "product_issue"  # Default
        
        # Should escalate for sensitive topics
        should_escalate = any(word in ticket_lower for word in [
            "fraud", "security", "account access", "password", "sensitive", "urgent"
        ])
        
        # Extract keywords (simple: longer words)
        words = ticket_text.split()
        keywords = [w for w in words if len(w) > 6][:5]
        
        return {
            "primary_domain": domain,
            "product_area": product_area,
            "request_type": request_type,
            "should_escalate": should_escalate,
            "keywords": keywords,
            "reasoning": "Fallback analysis"
        }


def get_reasoning_agent() -> ReasoningAgent:
    """Factory function."""
    return ReasoningAgent()
