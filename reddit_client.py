#!/usr/bin/env python3
"""
reddit_client.py
================
Fetches Reddit posts (and optionally top comments) for a search term using
Reddit's OFFICIAL API via PRAW. Using the official API keeps this compliant
with Reddit's terms and avoids the blocks/bans that come with raw scraping.

Setup (one time):
  1. Create a Reddit app at https://www.reddit.com/prefs/apps
     (choose "script" type) to get a client ID and client secret.
  2. Set these environment variables:
       REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USER_AGENT
"""

import os
from dataclasses import dataclass, field


@dataclass
class RedditPost:
    title: str
    score: int
    num_comments: int
    subreddit: str
    url: str
    body: str = ""
    top_comments: list[str] = field(default_factory=list)


def get_reddit_client():
    """Build a read-only PRAW client from environment variables."""
    import praw  # imported here so the parsing logic can be tested without praw

    client_id = os.environ.get("REDDIT_CLIENT_ID")
    client_secret = os.environ.get("REDDIT_CLIENT_SECRET")
    user_agent = os.environ.get("REDDIT_USER_AGENT", "topic-summarizer/1.0")

    if not client_id or not client_secret:
        raise RuntimeError(
            "Missing Reddit credentials. Set REDDIT_CLIENT_ID and "
            "REDDIT_CLIENT_SECRET (see README for how to get them)."
        )

    return praw.Reddit(
        client_id=client_id,
        client_secret=client_secret,
        user_agent=user_agent,
    )


def fetch_posts(
    query: str,
    limit: int = 25,
    subreddit: str = "all",
    sort: str = "relevance",
    time_filter: str = "year",
    include_comments: bool = True,
    comments_per_post: int = 3,
) -> list[RedditPost]:
    """
    Search Reddit for `query` and return structured posts.

    sort: relevance | hot | top | new | comments
    time_filter: all | year | month | week | day | hour
    """
    reddit = get_reddit_client()
    results: list[RedditPost] = []

    search_results = reddit.subreddit(subreddit).search(
        query, sort=sort, time_filter=time_filter, limit=limit
    )

    for submission in search_results:
        top_comments: list[str] = []
        if include_comments:
            try:
                submission.comments.replace_more(limit=0)  # skip "load more"
                for comment in submission.comments[:comments_per_post]:
                    text = getattr(comment, "body", "").strip()
                    if text and text not in ("[deleted]", "[removed]"):
                        top_comments.append(text)
            except Exception:
                pass  # one post's comments failing shouldn't kill the run

        results.append(
            RedditPost(
                title=submission.title,
                score=submission.score,
                num_comments=submission.num_comments,
                subreddit=str(submission.subreddit),
                url=f"https://reddit.com{submission.permalink}",
                body=(submission.selftext or "").strip(),
                top_comments=top_comments,
            )
        )

    return results
