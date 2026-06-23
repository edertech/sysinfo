import random
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

import feedparser


RSS_URL = "https://www.youtube.com/feeds/videos.xml?channel_id=UCegoQiMHYHprN_wLzAC0Vvw"

MIX_KEYWORDS = ["best of", "instant mix"]


@dataclass
class Video:
    title: str
    url: str
    views: Optional[int]
    published: Optional[datetime]


def is_mix(title: str) -> bool:
    lower = title.lower()
    return any(kw in lower for kw in MIX_KEYWORDS)


def parse_published(entry: dict) -> Optional[datetime]:
    published = entry.get("published_parsed") or entry.get("updated_parsed")
    if published:
        try:
            return datetime(*published[:6])
        except Exception:
            return None
    return None


def parse_views(entry: dict) -> Optional[int]:
    try:
        media_statistics = entry.get("media_statistics")
        if media_statistics and "views" in media_statistics:
            return int(media_statistics["views"])
    except (ValueError, TypeError):
        pass
    return None


def fetch_videos() -> list[Video]:
    feed = feedparser.parse(RSS_URL)
    if feed.bozo and not feed.entries:
        return []

    videos: list[Video] = []
    for entry in feed.entries:
        title = entry.get("title", "Untitled")
        if not is_mix(title):
            continue
        link = entry.get("link", "")
        videos.append(
            Video(
                title=title,
                url=link,
                views=parse_views(entry),
                published=parse_published(entry),
            )
        )
    return videos


def suggest() -> Optional[Video]:
    videos = fetch_videos()
    if not videos:
        return None
    return random.choice(videos)
