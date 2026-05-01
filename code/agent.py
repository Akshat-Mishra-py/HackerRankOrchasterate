"""
Main Agent Orchestrator: Coordinates Reasoning, Retrieval, Resolution, and Validation.
This is the core pipeline that ties everything together.
"""
import logging
from typing import Dict, Any, List
import pandas as pd

from config import INPUT_CSV, SAMPLE_CSV
from retriever import DocumentRetriever
from reasoning_agent import ReasoningAgent
from resolution_agent import ResolutionAgent
from validation_agent import ValidationAgent
from utils import format_ticket_for_llm, write_output_csv

logger = logging.getLogger(__name__)

class SupportTicketAgent:
    """Main agent that orchestrates the full ticket resolution pipeline."""
    
    def __init__(self, build_index: bool = True):
        """Initialize all sub-agents and retriever."""
        logger.info("[OK] Initializing Support Ticket Resolution Agent...")
        
        # Initialize components
        self.retriever = DocumentRetriever()
        self.reasoning_agent = ReasoningAgent()
        self.resolution_agent = ResolutionAgent()
        self.validation_agent = ValidationAgent()
        
        # Build index if needed
        if build_index:
            self.retriever.build_index(force_rebuild=False)
    
    def process_ticket(self, ticket: Dict[str, Any], index: int = 0) -> Dict[str, Any]:
        """
        Process a single support ticket through the full pipeline.
        
        Args:
            ticket: Ticket dict with Issue, Subject, Company, etc.
            index: Ticket index (for logging)
        
        Returns:
            Result dict with resolution, sources, confidence, validation
        """
        ticket_id = ticket.get("Issue", f"ticket_{index}")
        
        try:
            # Step 1: Format ticket
            ticket_text = format_ticket_for_llm(ticket)
            logger.info(f"[{index}] Processing: {ticket_id}")
            
            # Step 2: Reasoning Agent - Analyze what to retrieve
            analysis = self.reasoning_agent.analyze_ticket(ticket_text)
            domain = analysis.get("primary_domain", "claude")
            keywords = analysis.get("keywords", [])
            product_area = analysis.get("product_area", "General Support")
            request_type = analysis.get("request_type", "product_issue")
            should_escalate = analysis.get("should_escalate", False)
            reasoning = analysis.get("reasoning", "")
            logger.info(f"  -> Domain: {domain}, Product Area: {product_area}, Request Type: {request_type}, Escalate: {should_escalate}")
            
            # Step 3: Retrieval - Get relevant docs
            query = f"{ticket.get('Subject', '')} {ticket.get('Issue', '')}"
            if domain in ["claude", "hackerrank", "visa"]:
                context_docs = self.retriever.retrieve_by_domain(query, domain, top_k=5)
            else:
                context_docs = self.retriever.retrieve(query, top_k=5)
            
            logger.info(f"  -> Retrieved {len(context_docs)} documents")
            
            # Step 4: Resolution Agent - Generate answer (only if not escalating)
            if should_escalate:
                resolution = {
                    "resolution": "This ticket requires human review and has been escalated to our support team.",
                    "source_doc": "",
                    "confidence": 0.0,
                    "escalation_needed": True
                }
                logger.info(f"  -> Escalated: {reasoning}")
            else:
                resolution = self.resolution_agent.generate_resolution(
                    ticket_text=ticket_text,
                    context_docs=context_docs,
                    subject=ticket.get("Subject", "")
                )
                logger.info(f"  -> Generated resolution (confidence: {resolution.get('confidence', 0):.2f})")
            
            # Step 5: Validation Agent - Check quality (only if not escalated)
            if should_escalate:
                validation = {"quality_score": 0.0, "issues": [], "recommendation": "escalate"}
            else:
                validation = self.validation_agent.validate(
                    ticket_text=query[:500],
                    resolution=resolution.get("resolution", "")[:500],
                    sources=resolution.get("source_doc", "")[:200]
                )
            
            logger.info(f"  -> Validation score: {validation.get('quality_score', 0):.2f}")
            
            # Step 6: Compile result
            status = "escalated" if should_escalate or resolution.get("escalation_needed", False) else "replied"
            response = resolution.get("resolution", "")
            justification = f"{reasoning}. Validation issues: {', '.join(validation.get('issues', []))}"
            
            result = {
                "status": status,
                "product_area": product_area,
                "response": response,
                "justification": justification,
                "request_type": request_type
            }
            
            return result
        
        except Exception as e:
            logger.error(f"[ERR] Error processing ticket {ticket_id}: {e}")
            return {
                "ticket_id": ticket_id,
                "ticket_index": index,
                "resolution": "Error processing ticket. Please escalate to support.",
                "source_doc": "error_handler",
                "confidence": 0.0,
                "escalation_needed": True,
                "validation_score": 0.0,
                "validation_recommendation": "escalate",
                "error": str(e)
            }
    
    def process_batch(self, tickets: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Process multiple tickets.
        
        Args:
            tickets: List of ticket dicts
        
        Returns:
            List of results
        """
        results = []
        total = len(tickets)
        
        logger.info(f"\n[LOG] Processing {total} tickets...")
        
        for i, ticket in enumerate(tickets, 1):
            result = self.process_ticket(ticket, index=i-1)
            results.append(result)
            
            # Progress update every 10 tickets
            if i % 10 == 0:
                logger.info(f"  [LOG] Processed {i}/{total} tickets")
        
        logger.info(f"\n[OK] Completed all {total} tickets")
        return results
    
    def run(self, input_csv: str|None = None, output_csv: str|None = None) -> bool:
        """
        Full pipeline: read input, process all tickets, write output.
        
        Args:
            input_csv: Path to input CSV (default: from config)
            output_csv: Path to output CSV (default: from config)
        
        Returns:
            True if successful, False otherwise
        """
        import os
        from config import INPUT_CSV, OUTPUT_CSV
        from utils import read_input_csv
        
        input_csv = input_csv or INPUT_CSV
        output_csv = output_csv or OUTPUT_CSV
        
        # Check input exists
        if not os.path.exists(input_csv):
            logger.warning(f"Input CSV not found: {input_csv}. Using sample instead.")
            input_csv = SAMPLE_CSV
        
        # Read input
        tickets = read_input_csv(input_csv)
        if not tickets:
            logger.error("No tickets to process")
            return False
        
        # Process all tickets
        results = self.process_batch(tickets)
        
        # Write output
        input_df = pd.read_csv(input_csv)
        success = write_output_csv(output_csv, results, input_df)
        
        if success:
            logger.info(f"\n[OK] Results written to: {output_csv}")
        
        return success


def get_agent(build_index: bool = True) -> SupportTicketAgent:
    """Factory function to get agent instance."""
    return SupportTicketAgent(build_index=build_index)
