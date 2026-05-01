#!/usr/bin/env python3
"""
Quick validation script to test pipeline structure without API calls.
"""
import sys
import os

# Test imports
try:
    print("[OK] Testing imports...")
    import pandas as pd
    print("  - pandas: OK")
    import chromadb
    print("  - chromadb: OK")
    from anthropic import Anthropic
    print("  - anthropic: OK")
    from config import MODEL, ANTHROPIC_API_KEY, OUTPUT_CSV
    print("  - config: OK")
    from retriever import DocumentRetriever
    print("  - retriever: OK")
    from reasoning_agent import ReasoningAgent
    print("  - reasoning_agent: OK")
    from resolution_agent import ResolutionAgent
    print("  - resolution_agent: OK")
    from validation_agent import ValidationAgent
    print("  - validation_agent: OK")
    from utils import read_input_csv, write_output_csv
    print("  - utils: OK")
    
    print("\n[OK] All imports successful!")
    
    # Test data loading
    print("\n[OK] Testing data loading...")
    from config import SAMPLE_CSV
    tickets = read_input_csv(SAMPLE_CSV)
    print(f"  - Loaded {len(tickets)} sample tickets")
    if tickets:
        print(f"  - First ticket: {tickets[0].get('Subject', 'N/A')[:50]}...")
    
    # Test index building
    print("\n[OK] Testing ChromaDB index...")
    retriever = DocumentRetriever()
    count = retriever.build_index(force_rebuild=False)
    print(f"  - Index ready: {count} document chunks")
    
    # Test retrieval
    print("\n[OK] Testing retrieval...")
    results = retriever.retrieve("How do I access Claude?", top_k=3)
    print(f"  - Retrieved {len(results)} documents")
    if results:
        print(f"  - Top result source: {results[0]['metadata'].get('source', 'Unknown')[:50]}")
    
    print("\n[OK] All validation tests passed!")
    print("\nPipeline structure is ready. You can now run:")
    print("  python main.py --sample")
    
except Exception as e:
    print(f"\n[ERR] Validation failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
