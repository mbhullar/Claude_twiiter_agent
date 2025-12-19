#!/usr/bin/env python3
"""
Setup script for Twitter Research Sub-Agent

Run this to configure the MCP server for Claude CLI.
"""

import os
import json
import subprocess
import sys
from pathlib import Path


def main():
    print("=" * 60)
    print("Twitter Research Sub-Agent Setup")
    print("=" * 60)
    print()

    # Check Python version
    if sys.version_info < (3, 10):
        print("Error: Python 3.10+ required")
        sys.exit(1)

    # Install dependencies
    print("Installing dependencies...")
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
    print()

    # Get credentials
    print("Enter your API credentials:")
    print("-" * 40)

    twitter_token = input("Twitter Bearer Token: ").strip()
    anthropic_key = input("Anthropic API Key: ").strip()

    if not twitter_token or not anthropic_key:
        print("Error: Both credentials are required")
        sys.exit(1)

    # Create .env file
    env_path = Path(__file__).parent / ".env"
    with open(env_path, "w") as f:
        f.write(f"TWITTER_BEARER_TOKEN={twitter_token}\n")
        f.write(f"ANTHROPIC_API_KEY={anthropic_key}\n")

    print(f"\nCredentials saved to {env_path}")

    # Get Claude CLI config path
    print("\n" + "-" * 40)
    print("Claude CLI Configuration")
    print("-" * 40)

    # Default config locations
    if os.name == 'nt':  # Windows
        default_config = Path.home() / "AppData" / "Roaming" / "Claude" / "claude_desktop_config.json"
    else:  # macOS/Linux
        default_config = Path.home() / ".config" / "claude" / "claude_desktop_config.json"

    print(f"\nDefault config location: {default_config}")

    # Create MCP config
    script_path = str(Path(__file__).parent / "twitter_mcp_server.py").replace("\\", "\\\\")

    mcp_config = {
        "mcpServers": {
            "twitter-research": {
                "command": "python",
                "args": [script_path],
                "env": {
                    "TWITTER_BEARER_TOKEN": twitter_token,
                    "ANTHROPIC_API_KEY": anthropic_key
                }
            }
        }
    }

    # Check if config exists and merge
    if default_config.exists():
        print(f"Found existing config at {default_config}")
        with open(default_config) as f:
            existing = json.load(f)

        if "mcpServers" not in existing:
            existing["mcpServers"] = {}

        existing["mcpServers"]["twitter-research"] = mcp_config["mcpServers"]["twitter-research"]

        with open(default_config, "w") as f:
            json.dump(existing, f, indent=2)

        print("Updated existing Claude config with Twitter MCP server")
    else:
        # Save standalone config
        config_path = Path(__file__).parent / "claude_mcp_config.json"
        with open(config_path, "w") as f:
            json.dump(mcp_config, f, indent=2)

        print(f"\nMCP config saved to: {config_path}")
        print("\nTo use with Claude CLI, either:")
        print(f"  1. Copy this config to: {default_config}")
        print("  2. Or merge the mcpServers section into your existing config")

    print("\n" + "=" * 60)
    print("Setup Complete!")
    print("=" * 60)
    print("\nUsage examples:")
    print('  claude "Use twitter_search to find tweets about $NVDA"')
    print('  claude "Use twitter_research_agent to research AI sentiment"')
    print()


if __name__ == "__main__":
    main()
