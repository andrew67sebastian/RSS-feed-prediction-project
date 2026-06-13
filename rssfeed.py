import feedparser
import json
from datetime import datetime, timezone

RSS_FEEDS = {
    'Bloomberg Markets':  'https://feeds.bloomberg.com/markets/news.rss',
    # 'Bloomberg Politics': 'https://feeds.bloomberg.com/politics/news.rss',
    'Bloomberg Tech':     'https://feeds.bloomberg.com/technology/news.rss',
    # 'Bloomberg Wealth':   'https://feeds.bloomberg.com/wealth/news.rss',
    'Yahoo Finance':      'https://www.yahoo.com/news/rss/finance',
}


def _parse_date(entry) -> datetime | None:
    if entry.get('published_parsed'):
        return datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
    return None


def _parse_author(entry) -> str | None:
    author = entry.get('author') or entry.get('author_detail', {}).get('name')
    return author.strip() if author else None


def _parse_summary(entry) -> str | None:
    raw = entry.get('summary') or entry.get('description')
    if not raw:
        return None
    # Strip inline HTML tags for clean plain-text output
    import re
    text = re.sub(r'<[^>]+>', '', raw).strip()
    return text if text else None


_DATE_FMT = '%Y-%m-%d %H:%M:%S UTC'


def fetch_feeds() -> dict:
    today = datetime.now(timezone.utc).date()
    articles = []

    for source, url in RSS_FEEDS.items():
        feed = feedparser.parse(url)
        for entry in feed.entries:
            dt = _parse_date(entry)
            if dt is None or dt.date() != today:
                continue
            articles.append({
                'source':    source,
                'title':     entry.get('title', '').strip() or None,
                'summary':   _parse_summary(entry),
                'link':      entry.get('link') or None,
                'published': dt.strftime(_DATE_FMT),
                'author':    _parse_author(entry),
                '_dt':       dt,
            })

    articles.sort(key=lambda a: a['_dt'], reverse=True)
    for a in articles:
        del a['_dt']

    return {
        'fetched_at':     datetime.now(timezone.utc).strftime(_DATE_FMT),
        'date':           today.strftime('%Y-%m-%d'),
        'total_articles': len(articles),
        'articles':       articles,
    }


if __name__ == '__main__':
    result = fetch_feeds()
    print(json.dumps(result, indent=2, ensure_ascii=False))

