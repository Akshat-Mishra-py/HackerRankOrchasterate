"""
Utility functions: CSV I/O, logging, data validation.
"""
import csv
import json
import logging
from pathlib import Path
from typing import List, Dict, Any
import pandas as pd

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def read_input_csv(filepath: str) -> List[Dict[str, Any]]:
    """Read support tickets CSV."""
    try:
        df = pd.read_csv(filepath)
        tickets = df.to_dict('records')
        logger.info(f"✓ Loaded {len(tickets)} tickets from {filepath}")
        return tickets
    except Exception as e:
        logger.error(f"✗ Error reading CSV: {e}")
        return []

def write_output_csv(
    output_filepath: str,
    results: List[Dict[str, Any]],
    input_df: pd.DataFrame = None
) -> bool:
    """
    Write results to output CSV with original ticket data preserved.
    
    Args:
        output_filepath: Path to write CSV
        results: List of resolution dicts
        input_df: Original dataframe to preserve columns
    """
    try:
        # Create output dataframe
        output_data = []
        
        for i, result in enumerate(results):
            row = {
                "ticket_id": result.get("ticket_id", i),
                "resolution": result.get("resolution", ""),
                "source": result.get("source_doc", ""),
                "confidence": result.get("confidence", 0.0),
                "escalation": result.get("escalation_needed", False),
                "validation_score": result.get("validation_score", 0.0)
            }
            
            # Preserve original fields if available
            if input_df is not None and i < len(input_df):
                for col in ["Issue", "Subject", "Company", "Product Area"]:
                    if col in input_df.columns:
                        row[f"original_{col}"] = input_df.iloc[i][col]
            
            output_data.append(row)
        
        # Write CSV
        output_df = pd.DataFrame(output_data)
        output_df.to_csv(output_filepath, index=False)
        logger.info(f"✓ Wrote {len(output_data)} results to {output_filepath}")
        return True
    
    except Exception as e:
        logger.error(f"✗ Error writing CSV: {e}")
        return False

def format_ticket_for_llm(ticket: Dict[str, Any]) -> str:
    """Format ticket data into text for LLM processing."""
    parts = []
    
    if "Subject" in ticket:
        parts.append(f"Subject: {ticket['Subject']}")
    
    if "Issue" in ticket:
        parts.append(f"Issue: {ticket['Issue']}")
    
    if "Company" in ticket:
        parts.append(f"Company: {ticket['Company']}")
    
    if "Product Area" in ticket:
        parts.append(f"Product Area: {ticket['Product Area']}")
    
    return "\n".join(parts)

def safe_json_parse(text: str) -> Dict[str, Any]:
    """Safely parse JSON from text, with fallback."""
    import re
    try:
        # Try direct parse
        return json.loads(text)
    except:
        # Try extracting JSON from text
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except:
                pass
    
    # Fallback
    return {}

def truncate_text(text: str, max_length: int = 500) -> str:
    """Truncate text to max length."""
    if len(text) > max_length:
        return text[:max_length - 3] + "..."
    return text

def log_execution(
    ticket_id: Any,
    stage: str,
    result: Dict[str, Any],
    timestamp: str = None
) -> None:
    """Log agent execution details."""
    logger.info(f"[{ticket_id}] {stage}: {result.get('status', 'ok')}")

# Legacy functions (preserved for compatibility)
def fetchIssues(csv_path: str) -> pd.Series:
    """Fetches all the issues in the csv (legacy)"""
    dataFrame = pd.read_csv(csv_path, header=0)
    return dataFrame["Issue"]

def fillOutput(data: pd.Series, csv_path: str) -> None:
    """Fills the output with the relevant data (legacy)"""
    pass  # Handled by write_output_csv

    header=["issue","subject","company","response","product_area","status","request_type","justification"]
    with open(csv_path,"w") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(data)
