"""
Resolution Agent: Generates accurate resolutions based on retrieved documentation.
Core answer-generation engine.
"""
import json
import re
from typing import Dict, Any, List
from anthropic import Anthropic

from config import ANTHROPIC_API_KEY, MODEL, RESOLUTION_PROMPT

class ResolutionAgent:
    """Generates ticket resolutions using retrieved documentation."""
    
    def __init__(self):
        self.client = Anthropic(api_key=ANTHROPIC_API_KEY)
        self.model = MODEL
    
    def generate_resolution(
        self,
        ticket_text: str,
        context_docs: List[Dict[str, Any]],
        subject: str = ""
    ) -> Dict[str, Any]:
        """
        Generate a resolution for a ticket using provided documentation.
        
        Args:
            ticket_text: The customer's question/issue
            context_docs: Retrieved documentation chunks with metadata
            subject: Optional ticket subject line
        
        Returns:
            Resolution dict with answer, sources, confidence, etc.
        """
        # Format context for the LLM
        context = self._format_context(context_docs)
        
        # Build prompt
        full_prompt = RESOLUTION_PROMPT.format(
            ticket_text=f"{subject}\n\n{ticket_text}" if subject else ticket_text,
            context=context
        )
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1000,
                temperature=0.3,  # Lower temp for deterministic output
                messages=[
                    {"role": "user", "content": full_prompt}
                ]
            )
            
            text = response.content[0].text #type:ignore
            
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                try:
                    resolution = json.loads(json_match.group())
                    return self._validate_resolution(resolution, context_docs)
                except json.JSONDecodeError:
                    # Try to clean up common issues
                    cleaned = json_match.group().replace('\n', '').replace('\t', '')
                    try:
                        resolution = json.loads(cleaned)
                        return self._validate_resolution(resolution, context_docs)
                    except:
                        pass
            # If all JSON parsing fails, use fallback
            return self._create_fallback_resolution(ticket_text, context_docs)
        
        except Exception as e:
            print(f"[ERR] Resolution generation error: {e}")
            return self._create_fallback_resolution(ticket_text, context_docs)
    
    def _format_context(self, docs: List[Dict[str, Any]]) -> str:
        """Format retrieved documents for LLM context."""
        if not docs:
            return "[No relevant documentation found]"
        
        context_parts = []
        for i, doc in enumerate(docs, 1):
            source = doc.get("metadata", {}).get("source", "Unknown")
            content = doc.get("content", "")[:500]  # Limit chunk size
            context_parts.append(f"Source {i}: {source}\n{content}\n")
        
        return "\n---\n".join(context_parts)
    
    def _validate_resolution(
        self,
        resolution: Dict[str, Any],
        context_docs: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Validate and normalize resolution output."""
        # Ensure required fields
        if "resolution" not in resolution:
            resolution["resolution"] = resolution.get("answer", "Unable to resolve")
        
        if "confidence" not in resolution:
            resolution["confidence"] = 0.5
        else:
            # Normalize confidence to 0-1
            conf = resolution["confidence"]
            if isinstance(conf, str):
                conf = float(conf.strip("%")) / 100
            resolution["confidence"] = min(1.0, max(0.0, conf))
        
        if "source_doc" not in resolution:
            sources = [d.get("metadata", {}).get("source", "Unknown") for d in context_docs[:2]]
            resolution["source_doc"] = "; ".join(sources)
        
        if "escalation_needed" not in resolution:
            resolution["escalation_needed"] = resolution["confidence"] < 0.5
        
        return resolution
    
    def _create_fallback_resolution(
        self,
        ticket_text: str,
        context_docs: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Create a fallback resolution when LLM fails."""
        sources = [d.get("metadata", {}).get("source", "Unknown") for d in context_docs[:2]]
        
        return {
            "resolution": "We are working on resolving your issue. Please contact our support team for immediate assistance.",
            "source_doc": "; ".join(sources) if sources else "Support team",
            "confidence": 0.3,
            "escalation_needed": True
        }


def get_resolution_agent() -> ResolutionAgent:
    """Factory function."""
    return ResolutionAgent()
