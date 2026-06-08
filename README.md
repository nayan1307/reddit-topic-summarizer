# Reddit Topic Summarizer

**Find out what Reddit really thinks about anything — without reading 200 threads.**

Type a topic. Get back a clean, organized summary of what people across Reddit
are actually saying: the consensus, the disagreements, and the products or
resources they recommend most.

Useful for market research, product validation, content research, reputation
checks, or just deciding whether something is worth your money before you buy.

---

## Example

```bash
python main.py "best budget mechanical keyboard"
```

Returns a structured summary like:

> **Overview** — Most users agree budget mechanical keyboards have improved
> dramatically; the community consistently recommends a few models under $60.
>
> **Key points**
> - Hot-swappable switches are the most-praised feature at this price…
> - …
>
> **Notable disagreements** — Opinions split on membrane vs. mechanical for…
>
> **Standout recommendations** — Model X and Model Y are mentioned repeatedly…

Add `--save report.md` to write it to a file.

---

## Why it's built the right way

- **Uses Reddit's official API** (via PRAW), not raw scraping — stays within
  Reddit's terms and won't get blocked or banned.
- **Credentials via environment variables** — no keys hardcoded in the source.
- **Ranks by relevance** — highest-scored posts are summarized first, so the
  most-upvoted community opinions dominate the result.
- **Resilient** — if one post's comments fail to load, the run continues.
- **Configurable** — restrict to a subreddit, change post count, sort order,
  and time window from the command line.

---

## Setup

```bash
pip install -r requirements.txt
```

1. **Reddit credentials** — create a "script" app at
   <https://www.reddit.com/prefs/apps> to get a client ID and secret.
2. **Anthropic key** — from <https://console.anthropic.com>.
3. Copy `.env.example` to `.env` and fill in your values (or export them as
   environment variables).

---

## Usage

```bash
python main.py "topic to research"
python main.py "ozempic experiences" --subreddit medicine --limit 40
python main.py "is product X worth it" --sort top --time month
python main.py "topic" --no-comments --save summary.md
```

| Option | What it does |
|--------|--------------|
| `--subreddit` | Restrict the search to one subreddit (default: all) |
| `--limit` | How many posts to pull (default: 25) |
| `--sort` | relevance / hot / top / new / comments |
| `--time` | all / year / month / week / day / hour |
| `--no-comments` | Skip comments for a faster, cheaper run |
| `--save` | Also write the summary to a file |

---

## How it's structured

- `reddit_client.py` — fetches posts/comments via the official API
- `summarizer.py` — formats the content and calls the Anthropic API
- `main.py` — command-line interface tying them together

Fetching and summarizing are separate modules, so each can be reused or tested
on its own.

---

## Tech

Python · PRAW (Reddit API) · Anthropic API

> **Responsible use:** respects Reddit's API terms and rate limits. Summaries
> reflect public Reddit discussion only and shouldn't be treated as expert
> advice — especially for medical, legal, or financial topics.
