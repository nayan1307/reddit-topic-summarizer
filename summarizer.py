#!/usr/bin/env python3
"""
summarizer.py
=============
Takes structured Reddit posts and produces a clean, readable summary using
the Anthropic API. Separated from fetching so the formatting logic can be
tested without any network or API key.

Setup: set the ANTHROPIC_API_KEY environment variable.
"""

import os
from reddit_client import RedditPost


def build_corpus(posts: list[RedditPost], max_chars: int = 12000) -> str:
    """
    Flatten posts into a single text block for the model. Truncates to stay
    within a sane token budget; highest-scored posts come first so the most
    relevant content survives truncation.
    """
    ordered = sorted(posts, key=lambda p: p.score, reverse=True)
    chunks: list[str] = []
    total = 0

    for i, post in enumerate(ordered, 1):
        parts = [f"POST {i} (r/{post.subreddit}, score {post.score}): {post.title}"]
        if post.body:
            parts.append(f"  Body: {post.body[:600]}")
        for c in post.top_comments:
            parts.append(f"  Comment: {c[:300]}")
        chunk = "\n".join(parts)

        if total + len(chunk) > max_chars:
            # Always include at least the first (highest-scored) post, even if
            # it alone exceeds the budget -- truncate it rather than return nothing.
            if not chunks:
                chunks.append(chunk[:max_chars])
            break
        chunks.append(chunk)
        total += len(chunk)

    return "\n\n".join(chunks)


def summarize(posts: list[RedditPost], topic: str, model: str = "claude-sonnet-4-20250514") -> str:
    """Send the corpus to the Anthropic API and return a markdown summary."""
    import anthropic  # imported here so build_corpus can be tested standalone

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("Set the ANTHROPIC_API_KEY environment variable.")

    corpus = build_corpus(posts)
    if not corpus.strip():
        return "No content found to summarize."

    client = anthropic.Anthropic(api_key=api_key)

    prompt = f"""You are summarizing what Reddit users are saying about: "{topic}"

Below are real Reddit posts and comments. Produce a clear, neutral summary with:
1. **Overview** - 2-3 sentences capturing the general sentiment and main themes.
2. **Key points** - the most common opinions, advice, or findings (bullet points).
3. **Notable disagreements** - where opinions diverge, if any.
4. **Standout recommendations** - specific products/tools/resources frequently mentioned, if any.

Base everything ONLY on the content below. Do not invent details. If something
is unclear or thinly supported, say so.

REDDIT CONTENT:
{corpus}
"""

    response = client.messages.create(
        model=model,
        max_tokens=1500,
        messages=[{"role": "user", "content": prompt}],
    )

    return "".join(block.text for block in response.content if block.type == "text")
