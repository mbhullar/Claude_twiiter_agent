#!/usr/bin/env python3
"""
Quick test to verify Twitter API connection works
"""

import os
import sys
from dotenv import load_dotenv

# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# Load environment
load_dotenv()

def test_twitter_connection():
    """Test Twitter API connection"""
    import tweepy

    bearer_token = os.getenv("TWITTER_BEARER_TOKEN")
    if not bearer_token:
        print("ERROR: TWITTER_BEARER_TOKEN not found in .env")
        return False

    print(f"Bearer token found: {bearer_token[:20]}...")

    try:
        client = tweepy.Client(bearer_token=bearer_token)

        # Simple test search
        tweets = client.search_recent_tweets(
            query="python programming",
            max_results=10
        )

        if tweets.data:
            print(f"SUCCESS: Found {len(tweets.data)} tweets")
            print("\nSample tweet:")
            print(f"  {tweets.data[0].text[:100]}...")
            return True
        else:
            print("WARNING: Search returned no results (API may be rate limited)")
            return True

    except tweepy.TweepyException as e:
        print(f"ERROR: Twitter API error: {e}")
        return False


def test_anthropic_connection():
    """Test Anthropic API connection"""
    import anthropic

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("ERROR: ANTHROPIC_API_KEY not found in .env")
        return False

    print(f"Anthropic key found: {api_key[:20]}...")

    try:
        client = anthropic.Anthropic(api_key=api_key)

        response = client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=50,
            messages=[{"role": "user", "content": "Say 'test successful' in 3 words"}]
        )

        print(f"SUCCESS: Claude responded: {response.content[0].text}")
        return True

    except Exception as e:
        print(f"ERROR: Anthropic API error: {e}")
        return False


if __name__ == "__main__":
    print("=" * 50)
    print("Twitter Research Sub-Agent - Connection Test")
    print("=" * 50)
    print()

    print("Testing Twitter API...")
    print("-" * 30)
    twitter_ok = test_twitter_connection()
    print()

    print("Testing Anthropic API...")
    print("-" * 30)
    anthropic_ok = test_anthropic_connection()
    print()

    print("=" * 50)
    if twitter_ok and anthropic_ok:
        print("All tests passed! Ready to use.")
    else:
        print("Some tests failed. Check your credentials.")
    print("=" * 50)
