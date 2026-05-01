#!/usr/bin/env python3
"""
Main Entry Point for HackerRank Orchestrate Support Ticket Resolution Agent

This is the mandatory entry point specified in AGENTS.md §6 (Project Contract).
Evaluator will call: python code/main.py

Reads: support_issues/support_tickets.csv
Writes: support_issues/output.csv

Usage:
    python main.py                          # Process full dataset
    python main.py --sample                 # Process sample dataset
    python main.py --rebuild-index          # Rebuild index first
"""
import sys
import argparse
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="HackerRank Orchestrate Support Ticket Resolution Agent"
    )
    parser.add_argument(
        "--sample",
        action="store_true",
        help="Process sample dataset instead of full"
    )
    parser.add_argument(
        "--rebuild-index",
        action="store_true",
        help="Rebuild ChromaDB index"
    )
    parser.add_argument(
        "--input",
        type=str,
        help="Input CSV path (optional)"
    )
    parser.add_argument(
        "--output",
        type=str,
        help="Output CSV path (optional)"
    )
    
    args = parser.parse_args()
    
    try:
        # Import agents and config
        from agent import SupportTicketAgent
        from config import INPUT_CSV, SAMPLE_CSV, OUTPUT_CSV
        
        # Determine input CSV
        input_csv = args.input or (SAMPLE_CSV if args.sample else INPUT_CSV)
        output_csv = args.output or OUTPUT_CSV
        
        # Initialize agent (this builds index)
        logger.info("[OK] Starting Support Ticket Resolution Pipeline")
        agent = SupportTicketAgent(build_index=True)
        
        # Run pipeline
        success = agent.run(input_csv=input_csv, output_csv=output_csv)
        
        if success:
            logger.info("[OK] Pipeline completed successfully")
            return 0
        else:
            logger.error("[ERR] Pipeline failed")
            return 1
    
    except Exception as e:
        logger.error(f"[ERR] Fatal error: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
