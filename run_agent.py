#!/usr/bin/env python3
"""
Direct CLI interface to run the Twitter Research Sub-Agent

Usage:
    python run_agent.py "research sentiment on AI stocks"
    python run_agent.py "find tweets about $NVDA options"
"""

import os
import sys
from dotenv import load_dotenv

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# Load environment
load_dotenv()

def main():
    if len(sys.argv) < 2:
        print("Usage: python run_agent.py \"your research task\"")
        print()
        print("Examples:")
        print('  python run_agent.py "research sentiment on AI stocks"')
        print('  python run_agent.py "find tweets about $NVDA options"')
        print('  python run_agent.py "what are people saying about $SPY today"')
        sys.exit(1)

    task = " ".join(sys.argv[1:])

    # Check credentials
    if not os.getenv("TWITTER_BEARER_TOKEN"):
        print("ERROR: TWITTER_BEARER_TOKEN not set in .env")
        sys.exit(1)

    if not os.getenv("ANTHROPIC_API_KEY"):
        print("ERROR: ANTHROPIC_API_KEY not set in .env")
        sys.exit(1)

    print("=" * 60)
    print("Twitter Research Sub-Agent")
    print("=" * 60)
    print()
    print(f"Task: {task}")
    print()
    print("Starting autonomous research...")
    print("-" * 60)
    print()

    from twitter_mcp_server import run_twitter_sub_agent

    try:
        result = run_twitter_sub_agent(task)
        print(result)
    except Exception as e:
        print(f"ERROR: {e}")
        sys.exit(1)

    print()
    print("-" * 60)
    print("Research complete!")


if __name__ == "__main__":
    main()
