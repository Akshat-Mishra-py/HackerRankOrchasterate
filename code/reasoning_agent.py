"""
Reasoning Agent: Analyzes support tickets and determines what documents to retrieve.
Lightweight decision engine to guide retrieval strategy.
"""
import json
import re
from typing import Dict, Any, Optional
from anthropic import Anthropic

from config import ANTHROPIC_API_KEY, MODEL, REASONING_PROMPT

class ReasoningAgent:
    """Analyzes tickets to determine retrieval strategy."""
    
    def __init__(self):
        self.client = Anthropic(api_key=ANTHROPIC_API_KEY)
        self.model = MODEL
    
    def analyze_ticket(self, ticket_text: str) -> Dict[str, Any]:
        """
        Analyze a ticket and determine:
        - Primary domain (claude, hackerrank, visa)
        - Category (billing, technical, account, features)
        - Keywords for retrieval
        
        Returns structured analysis.
        """
        prompt = REASONING_PROMPT.format(ticket_text=ticket_text)
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=500,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            text = response.content[0].text
            
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                analysis = json.loads(json_match.group())
                return analysis
            else:
                # Fallback: parse from text
                return self._parse_fallback(ticket_text)
        
        except Exception as e:
            print(f"✗ Reasoning agent error: {e}")
            return self._parse_fallback(ticket_text)
    
    def _parse_fallback(self, ticket_text: str) -> Dict[str, Any]:
        """Fallback keyword-based analysis."""
        ticket_lower = ticket_text.lower()
        
        # Determine domain
        if any(word in ticket_lower for word in ["claude", "bedrock", "anthropic"]):
            domain = "claude"
        elif any(word in ticket_lower for word in ["hackerrank", "interview", "test", "contest"]):
            domain = "hackerrank"
        elif any(word in ticket_lower for word in ["visa", "payment", "card"]):
            domain = "visa"
        else:
            domain = "claude"  # Default
        
        # Determine category
        if any(word in ticket_lower for word in ["billing", "payment", "cost", "price", "charge"]):
            category = "billing"
        elif any(word in ticket_lower for word in ["error", "bug", "not working", "crash", "issue"]):
            category = "technical"
        elif any(word in ticket_lower for word in ["account", "access", "login", "password", "auth"]):
            category = "account"
        elif any(word in ticket_lower for word in ["feature", "how", "what", "can i"]):
            category = "features"
        else:
            category = "other"
        
        # Extract keywords (simple: longer words)
        words = ticket_text.split()
        keywords = [w for w in words if len(w) > 6][:5]
        
        return {
            "primary_domain": domain,
            "category": category,
            "keywords": keywords,
            "reasoning": "Fallback analysis"
        }


def get_reasoning_agent() -> ReasoningAgent:
    """Factory function."""
    return ReasoningAgent()
