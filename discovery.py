import feedparser
import requests
from firecrawl import Firecrawl
import xml.etree.ElementTree as ET
import traceback

from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit,urlunsplit
from datetime import datetime,timezone
from email.utils import parsedate_to_datetime
from config import FIRECRAWL_API_KEY,TARGET_SITES

from tracking import (get_last_run_time,filter_new_articles)

fc = Firecrawl(api_key=FIRECRAWL_API_KEY)

HEADERS = {
    "User-Agent":"Mozilla/5.0 NewsletterAgent/1.0"
}
TIMEOUT = 20

def get_page(url):
    response = requests.get(
        url,headers=HEADERS,timeout=TIMEOUT
    )
    response.raise_for_status()
    return response


def normalize_date(value):
    if not value:
        return None

    value = str(value).strip()

    #ISO Format
    try:
        date = datetime.fromisoformat(value.replace("Z","+00:00"))
        if date.tzinfo is None:
                    date = date.replace(tzinfo=timezone.utc)
        return date.astimezone(timezone.utc).isoformat()
    except ValueError:
        traceback.print_exc()
        pass
    
    try:
        date = parsedate_to_datetime(value)    
        if date.tzinfo is None:
            date = date.replace(tzinfo=timezone.utc)
        return date.astimezone(timezone.utc).isoformat()
    except (ValueError,TypeError):
        traceback.print_exc()
        return None

def normalize_url(url):
    parts = urlsplit(url)
    return urlunsplit((parts.scheme,parts.netloc,parts.path,parts.query,""))

class FeedParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.feeds = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() != "link":
            return

        attrs = dict(attrs)
        rel = attrs.get("rel","").lower()
        feed_type = attrs.get("type","").lower()

        if "alternate" in rel and ("res" in feed_type or "atom" in feed_type):
            href = attrs.get("href")
            if href:
                self.feeds.append(href)


def discover_feed_urls(site):
    urls = list(site.get("feed_urls",[]))

    if urls:
        return urls

    try:
        response = get_page(site["url"])
        parser = FeedParser()
        parser.feed(response.text)

        for feed_url in parser.feeds:
            urls.append(urljoin(site["url"],feed_url))

    except Exception as e:
        traceback.print_exc()
        print(f"Feed Autodiscovery failed:{e}")

    return list(dict.fromkeys(urls))


def discover_rss(site):
    articles = []
    feed_urls = discover_feed_urls(site)

    for feed_url in feed_urls:
        try:
            response = get_page(feed_url)
            feed = feedparser.parse(response.content)

            if site["name"] == "Google Developers Blog":
                print("\nFEED METADATA:")
                print(feed.feed)
                
                print("\nRAW RSS XML:")
                print(response.text[:6000])

            print(f"Feed: {feed_url} | "
                  f"Entries: {len(feed.entries)}"
                  )

            for entry in feed.entries:
                if site["name"] == "Google Developers Blog":
                    print("\n--- GOOGLE FEED DATE DEBUG ---")
                    print("Available fields:", entry.keys())
                    
                    for field in [
                        "published", "updated", "created",
                        "date", "dc_date",
                        "published_parsed", "updated_parsed"]:
                        print(f"{field}: {entry.get(field)}")
                    print("------------------------------")
                date_value = (
                    entry.get("published")
                    or entry.get("updated")
                    or entry.get("created")
                    or entry.get("dc_date")
                )
                parsed_date = (
                    entry.get("published_parsed")
                    or entry.get("updated_parsed")
                )

                published_date = None

                if parsed_date:
                    try:
                        published_date = datetime(
                            *parsed_date[:6],
                            tzinfo=timezone.utc
                        ).isoformat()
                    except (TypeError,ValueError):
                        traceback.print_exc()
                        pass
                if not published_date and date_value:
                    published_date = normalize_date(date_value)

                title = entry.get("title","").strip()
                link = normalize_url(entry.get("link",""))

                if not link:
                    continue

                articles.append({
                    "title":title,
                    "url":link,
                    "published_date":published_date,
                    "source":site["name"],
                    "summary":entry.get("summary","")
                })
        except Exception as e:
            traceback.print_exc()
            print(f"RSS failed ({feed_url}) : {e}")
    return articles

def discover_sitemap_urls(site):
    sitemap_urls = []

    try:
        robots_url = urljoin(site["url"],"/robots.txt")
        response = get_page(robots_url)

        for line in response.text.splitlines():
            if line.lower().startswith("sitemap"):
                sitemap_urls.append(line.split(":",1)[1].strip())

    except Exception:
        traceback.print_exc()
        pass

    for path in ["/sitemap.xml","/sitemap_index.xml"]:
        sitemap_urls.append(urljoin(site["url"],path))

    return list(dict.fromkeys(sitemap_urls))

def parse_sitemap(sitemap_url,visited=None,depth=0):
    if visited is None:
        visited = set()

    if sitemap_url in visited or depth > 3:
        return[]

    visited.add(sitemap_url)
    articles = []

    try:
        response = get_page(sitemap_url)
        root = ET.fromstring(response.content)

        if root.tag.endswith("sitemapindex"):
            for sitemap in root.findall(".//{*}sitemap"):
                loc = sitemap.findtext("{*}loc")
                if loc:
                    articles.extend(parse_sitemap(loc,visited,depth+1))

        elif root.tag.endswith("urlset"):
            for item in root.findall(".//{*}url"):
                loc = item.findtext("{*}loc")
                lastmod = item.findtext("{*}lastmod")

                if loc:
                    articles.append({
                        "url":normalize_url(loc),
                        "title":"",
                        "published":None,
                        "last_modified":normalize_date(lastmod),
                        "date_source":"sitemap_lastmod" if lastmod else None,
                        "discovery_method":"sitemap",
                        "source":sitemap_url
                    })

    except Exception as e:
        traceback.print_exc()
        print(f"Sitemap failed {(sitemap_url)}: {e}")

    return articles

def discover_sitemap(site):
    articles = []
    for sitemap_url in discover_sitemap_urls(site):
        articles.extend(parse_sitemap(sitemap_url))

    return articles

def discover_site(site):
    print(f"Checking RSS feeds: {site['name']}")
    articles = discover_rss(site)

    if articles:
        print(f"RSS Discovered:{len(articles)}")
        return articles
    print("RSS returned no articles.")
    if site.get("use_sitemap",True):
        print("Trying sitemap fallback...")
        return discover_sitemap(site)

    return []

def discover_firecrawl(url):
    result = fc.map(url)

    return [
        {
            "url":link.url if hasattr(link,"url") else link,
            "title":getattr(link,"title","") or "",
            "published":None,
            "source":url
        }
        for link in result.links
    ]

def discover_all():
    all_articles = []

    for site in TARGET_SITES:
        if not site.get("enabled",True):
            continue


        print(f"Discovering: {site['name']}")

        articles = discover_site(site)

        for article in articles:
            article["source_name"] = site["name"]

        dated = sum(bool(a["published_date"]) for a in articles)
        # sitemap_dated = sum(bool(a["last_modified"]) for a in articles)
        print(f"Found: {len(articles)} |"

              f"Published dates: {dated} |")
            #   f"Sitemap lastmod: {sitemap_dated}")

        all_articles.extend(articles)

    unique = {}

    for article in all_articles:
        url = article["url"]
        existing = unique.get(url)

        if existing is None or (not existing.get("published_date") and article.get("published_date")):
            unique[url] = article

    return list(unique.values())

if __name__ == "__main__":
    run_started_at = datetime.now(timezone.utc)
    articles = discover_all()

    last_run = get_last_run_time()
    new_articles = filter_new_articles(articles,last_run)

    # dated = sum(bool(a["published_date"]) for a in articles)
    # unknown = len(articles) - dated

    print("\n--- New Articles ---")
    print(f"Previously checked: {last_run}")
    print(f"Discovered: {len(articles)}")
    print(f"New articles: {len(new_articles)}")

    for article in new_articles:
        print(article["title"])
        print(article["published_date"])
        print(article["url"])

    # print("\n--- Discovery Summary ---")
    # print(f"Total URLs: {len(articles)}")
    # print(f"Published dates available: {dated}")
    # print(f"Unknown publication dates: {unknown}")
