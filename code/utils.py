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
        df = pd.read_csv(filepath).fillna("")
        tickets = df.to_dict('records')
        logger.info(f"[OK] Loaded {len(tickets)} tickets from {filepath}")
        return tickets
    except Exception as e:
        logger.error(f"[ERR] Error reading CSV: {e}")
        return []

def write_output_csv(
    output_filepath: str,
    results: List[Dict[str, Any]],
    input_df: pd.DataFrame = None
) -> bool:
    """
    Write results to output CSV with required columns per problem_statement.md.
    
    Args:
        output_filepath: Path to write CSV
        results: List of result dicts with status, product_area, response, justification, request_type
        input_df: Original dataframe (preserved for compatibility)
    
    Returns:
        True if successful, False otherwise
    """
    try:
        # Create output dataframe with required columns
        output_data = []
        
        for result in results:
            row = {
                "status": result.get("status", "escalated"),
                "product_area": result.get("product_area", "General Support"),
                "response": result.get("response", ""),
                "justification": result.get("justification", ""),
                "request_type": result.get("request_type", "product_issue")
            }
            
            output_data.append(row)
        
        # Write CSV
        output_df = pd.DataFrame(output_data)
        output_df.to_csv(output_filepath, index=False, encoding="utf-8")
        logger.info(f"[OK] Wrote {len(output_data)} results to {output_filepath}")
        return True
    
    except Exception as e:
        logger.error(f"[ERR] Error writing CSV: {e}")
        return False

def format_ticket_for_llm(ticket: Dict[str, Any]) -> str:
    """Format ticket data into text for LLM processing."""
    parts = []
    
    if "Subject" in ticket and ticket["Subject"] not in [None, ""]:
        parts.append(f"Subject: {str(ticket['Subject'])}")
    
    if "Issue" in ticket and ticket["Issue"] not in [None, ""]:
        parts.append(f"Issue: {str(ticket['Issue'])}")
    
    if "Company" in ticket and ticket["Company"] not in [None, ""]:
        parts.append(f"Company: {str(ticket['Company'])}")
    
    if "Product Area" in ticket and ticket["Product Area"] not in [None, ""]:
        parts.append(f"Product Area: {str(ticket['Product Area'])}")
    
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
