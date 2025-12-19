#!/usr/bin/env python3
"""
Twitter/X Research Sub-Agent MCP Server

This MCP server provides Twitter search capabilities that can be used
by Claude CLI. It spawns a specialized sub-agent for comprehensive research.
"""

import os
import json
import asyncio
from typing import Any
from dotenv import load_dotenv

import anthropic
import tweepy
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Load environment variables
load_dotenv()

# Initialize clients
server = Server("twitter-research-agent")

def get_twitter_client() -> tweepy.Client:
    """Get authenticated Twitter client"""
    bearer_token = os.getenv("TWITTER_BEARER_TOKEN")
    if not bearer_token:
        raise ValueError("TWITTER_BEARER_TOKEN not set in environment")
    return tweepy.Client(bearer_token=bearer_token)


def search_twitter(query: str, max_results: int = 20) -> list[dict]:
    """
    Search Twitter for recent tweets matching the query.

    Supports Twitter search operators:
    - from:username - tweets from specific user
    - to:username - replies to user
    - $TICKER - cashtags for stocks
    - #hashtag - hashtags
    - "exact phrase" - exact match
    - -word - exclude word
    - lang:en - language filter
    """
    try:
        client = get_twitter_client()
        tweets = client.search_recent_tweets(
            query=query,
            max_results=min(max_results, 100),  # API limit
            tweet_fields=['created_at', 'public_metrics', 'author_id', 'lang'],
            expansions=['author_id'],
            user_fields=['username', 'name', 'verified']
        )

        if not tweets.data:
            return []

        # Build user lookup
        users = {u.id: u for u in (tweets.includes.get('users', []) if tweets.includes else [])}

        results = []
        for tweet in tweets.data:
            author = users.get(tweet.author_id, None)
            results.append({
                "text": tweet.text,
                "created_at": str(tweet.created_at),
                "author": author.username if author else "unknown",
                "author_name": author.name if author else "Unknown",
                "metrics": {
                    "likes": tweet.public_metrics.get('like_count', 0),
                    "retweets": tweet.public_metrics.get('retweet_count', 0),
                    "replies": tweet.public_metrics.get('reply_count', 0)
                }
            })

        return results

    except tweepy.TweepyException as e:
        return [{"error": f"Twitter API error: {str(e)}"}]


def run_twitter_sub_agent(task: str) -> str:
    """
    Spawn a specialized Claude sub-agent for Twitter research.

    This sub-agent can autonomously make multiple Twitter searches
    to comprehensively research a topic.
    """
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return "Error: ANTHROPIC_API_KEY not set"

    client = anthropic.Anthropic(api_key=api_key)

    tools = [{
        "name": "search_twitter",
        "description": """Search Twitter/X for recent tweets.

Supports operators:
- from:username - tweets from specific user
- $TICKER - stock cashtags (e.g., $NVDA, $SPY)
- #hashtag - hashtags
- "exact phrase" - exact match
- -word - exclude word
- lang:en - language filter
- is:verified - only verified accounts

Examples:
- "$NVDA options" - find tweets about NVDA options
- "from:elonmusk AI" - Elon's tweets about AI
- "#earnings $AAPL" - Apple earnings discussion""",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Twitter search query with optional operators"
                },
                "max_results": {
                    "type": "integer",
                    "description": "Number of tweets to return (max 100)",
                    "default": 20
                }
            },
            "required": ["query"]
        }
    }]

    system_prompt = """You are a Twitter/X research sub-agent. Your job is to thoroughly research topics by searching Twitter.

Guidelines:
1. Make MULTIPLE searches with different queries to get comprehensive results
2. Try variations: different keywords, hashtags, cashtags, influential accounts
3. Look for diverse perspectives and sources
4. Summarize findings with key insights, sentiment, and notable tweets
5. Note the engagement levels (likes, retweets) to identify impactful tweets

When researching financial topics:
- Search for cashtags ($TICKER)
- Look for options flow mentions
- Find sentiment from known traders/analysts
- Check for news catalysts

Always provide a clear, organized summary of your findings."""

    messages = [{"role": "user", "content": task}]

    # Agentic loop - let sub-agent make multiple tool calls
    max_iterations = 10
    iteration = 0

    while iteration < max_iterations:
        iteration += 1

        response = client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=4096,
            system=system_prompt,
            tools=tools,
            messages=messages
        )

        # Check if we're done
        if response.stop_reason == "end_turn":
            # Extract final text response
            for block in response.content:
                if hasattr(block, 'text'):
                    return block.text
            return "Research complete but no summary generated."

        # Handle tool use
        if response.stop_reason == "tool_use":
            # Add assistant's response to messages
            messages.append({"role": "assistant", "content": response.content})

            # Process each tool call
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    if block.name == "search_twitter":
                        result = search_twitter(**block.input)
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": json.dumps(result, indent=2)
                        })

            # Add tool results
            messages.append({"role": "user", "content": tool_results})
        else:
            # Unexpected stop reason
            break

    return "Research ended: maximum iterations reached"


# Register MCP tools
@server.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools"""
    return [
        Tool(
            name="twitter_search",
            description="Search Twitter/X for recent tweets matching a query. Returns tweets with author info and engagement metrics.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Twitter search query (supports operators like $TICKER, from:user, #hashtag)"
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "Number of results (default 20, max 100)",
                        "default": 20
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="twitter_research_agent",
            description="""Spawn a specialized sub-agent that autonomously researches a topic on Twitter/X.

The sub-agent will:
- Make multiple targeted searches
- Analyze sentiment and trends
- Find influential voices and viral content
- Provide a comprehensive summary

Use this for in-depth research rather than simple searches.""",
            inputSchema={
                "type": "object",
                "properties": {
                    "task": {
                        "type": "string",
                        "description": "Research task description (e.g., 'Research sentiment on NVDA options flow')"
                    }
                },
                "required": ["task"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """Handle tool calls"""

    if name == "twitter_search":
        results = search_twitter(
            query=arguments["query"],
            max_results=arguments.get("max_results", 20)
        )
        return [TextContent(type="text", text=json.dumps(results, indent=2))]

    elif name == "twitter_research_agent":
        # Run sub-agent in thread pool to not block
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None,
            run_twitter_sub_agent,
            arguments["task"]
        )
        return [TextContent(type="text", text=result)]

    else:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]


async def main():
    """Run the MCP server"""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
