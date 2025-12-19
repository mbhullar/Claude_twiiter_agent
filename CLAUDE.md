# Twitter Research Sub-Agent

This project provides a Twitter/X research sub-agent for Claude CLI via MCP.

## Available Tools

### `twitter_search`
Direct Twitter search. Use for quick, single queries.

```
Search Twitter for: $NVDA options flow
```

### `twitter_research_agent`
Spawns an autonomous sub-agent that performs comprehensive research with multiple searches.

```
Research sentiment and unusual activity around NVDA options
```

## Search Operators

- `$TICKER` - Stock cashtags (e.g., $NVDA, $SPY, $AAPL)
- `from:username` - Tweets from specific user
- `to:username` - Replies to user
- `#hashtag` - Hashtag search
- `"exact phrase"` - Exact phrase match
- `-word` - Exclude word
- `lang:en` - Language filter
- `is:verified` - Only verified accounts

## Example Queries

- `$NVDA unusual options activity`
- `from:unusual_whales $SPY`
- `#earnings $AAPL -spam`
- `"0DTE" $SPY options`
