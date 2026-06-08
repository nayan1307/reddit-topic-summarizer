#!/usr/bin/env python3
"""
main.py - Reddit Topic Summarizer
=================================
Search Reddit for a topic and get an AI-generated summary of what people
are saying.

Usage:
    python main.py "best budget mechanical keyboard"
    python main.py "ozempic side effects" --subreddit medicine --limit 40
    python main.py "is X worth it" --no-comments --save summary.md
"""

import argparse
import sys

from reddit_client import fetch_posts
from summarizer import summarize


def main() -> None:
    parser = argparse.ArgumentParser(description="Summarize Reddit discussion on a topic.")
    parser.add_argument("query", help="Search term or topic.")
    parser.add_argument("--subreddit", default="all", help="Restrict to a subreddit (default: all).")
    parser.add_argument("--limit", type=int, default=25, help="Number of posts to pull (default: 25).")
    parser.add_argument("--sort", default="relevance",
                        choices=["relevance", "hot", "top", "new", "comments"])
    parser.add_argument("--time", default="year", dest="time_filter",
                        choices=["all", "year", "month", "week", "day", "hour"])
    parser.add_argument("--no-comments", action="store_true", help="Skip fetching comments (faster).")
    parser.add_argument("--save", help="Also write the summary to this file.")
    args = parser.parse_args()

    print(f"Searching Reddit for: {args.query!r} ...", file=sys.stderr)
    posts = fetch_posts(
        query=args.query,
        limit=args.limit,
        subreddit=args.subreddit,
        sort=args.sort,
        time_filter=args.time_filter,
        include_comments=not args.no_comments,
    )

    if not posts:
        print("No posts found for that query.", file=sys.stderr)
        sys.exit(1)

    print(f"Found {len(posts)} posts. Summarizing ...", file=sys.stderr)
    summary = summarize(posts, topic=args.query)

    print("\n" + "=" * 60)
    print(summary)
    print("=" * 60)

    if args.save:
        with open(args.save, "w", encoding="utf-8") as fh:
            fh.write(f"# Reddit summary: {args.query}\n\n")
            fh.write(summary)
            fh.write(f"\n\n---\n_Based on {len(posts)} posts._\n")
        print(f"\nSaved to {args.save}", file=sys.stderr)


if __name__ == "__main__":
    main()
