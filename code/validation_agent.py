"""
Validation Agent: Validates resolutions for quality, accuracy, and hallucination risk.
Final guardrail before output.
"""
import json
import re
from typing import Dict, Any
from types import SimpleNamespace
from anthropic import Anthropic
from langchain_google_genai import ChatGoogleGenerativeAI
from config import ANTHROPIC_API_KEY, MODEL, VALIDATION_PROMPT, GEMINI_API_KEY

class ValidationAgent:
    """Validates generated resolutions."""
    
    def __init__(self):
        # self.client = Anthropic(api_key=ANTHROPIC_API_KEY)
        self.model = MODEL
        self.client = ChatGoogleGenerativeAI(google_api_key= GEMINI_API_KEY,model = self.model)
    
    def validate(
        self,
        ticket_text: str,
        resolution: str,
        sources: str
    ) -> Dict[str, Any]:
        """
        Validate a resolution for quality and hallucination risk.
        
        Returns dict with:
        - quality_score (0-1)
        - issues (list of problems)
        - recommendation (approve/revise/escalate)
        """
        prompt = VALIDATION_PROMPT.format(
            ticket_text=ticket_text[:500],  # Truncate
            resolution=resolution[:500],
            sources=sources[:200]
        )
        
        try:
            '''
            response = self.client.messages.create(
                model=self.model,
                max_tokens=500,
                temperature=0.2,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )'''
            response =self.client.invoke(prompt)
            text = response.content[0]["text"] #type:ignore
            
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                try:
                    validation = json.loads(json_match.group())
                    return self._normalize_validation(validation)
                except json.JSONDecodeError:
                    # Try to clean up common issues
                    cleaned = json_match.group().replace('\n', '').replace('\t', '')
                    try:
                        validation = json.loads(cleaned)
                        return self._normalize_validation(validation)
                    except:
                        pass
            # If all JSON parsing fails, use default
            return self._create_default_validation()
        
        except Exception as e:
            print(f"[ERR] Validation error: {e}")
            return self._create_default_validation()
    
    def _normalize_validation(self, validation: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize validation output."""
        # Ensure required fields
        if "quality_score" not in validation:
            validation["quality_score"] = 0.5
        else:
            try:
                score = float(validation["quality_score"])
                validation["quality_score"] = min(1.0, max(0.0, score))
            except:
                validation["quality_score"] = 0.5
        
        if "issues" not in validation:
            validation["issues"] = []
        elif isinstance(validation["issues"], str):
            validation["issues"] = [validation["issues"]]
        
        if "recommendation" not in validation:
            if validation["quality_score"] > 0.7:
                validation["recommendation"] = "approve"
            elif validation["quality_score"] > 0.4:
                validation["recommendation"] = "revise"
            else:
                validation["recommendation"] = "escalate"
        
        return validation
    
    def _create_default_validation(self) -> Dict[str, Any]:
        """Create a default validation when LLM fails."""
        return {
            "quality_score": 0.5,
            "issues": ["Unable to validate"],
            "recommendation": "escalate"
        }
    
    def should_escalate(self, validation: Dict[str, Any]) -> bool:
        """Determine if ticket should be escalated."""
        score = validation.get("quality_score", 0.5)
        rec = validation.get("recommendation", "escalate")
        
        return score < 0.6 or rec in ["revise", "escalate"]


def get_validation_agent() -> ValidationAgent:
    """Factory function."""
    return ValidationAgent()
