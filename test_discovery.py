
import json
from datetime import datetime, timezone
from discovery import discover_all

# DD-MM-YYYY
START_DATE = datetime(2026, 11, 12, tzinfo=timezone.utc)

def parse_date(value):
    if not value:
        return None

    try:
        from email.utils import parsedate_to_datetime
        date = parsedate_to_datetime(value)

        if date.tzinfo is None:
            date = date.replace(tzinfo=timezone.utc)

        return date
    except Exception:
        pass

    try:
        date = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

        if date.tzinfo is None:
            date = date.replace(tzinfo=timezone.utc)

        return date
    except Exception:
        return None


def main():
    print("\nStarting website discovery...\n")

    articles = discover_all()

    matched = []
    unknown_dates = []

    for article in articles:
        published = parse_date(article.get("published"))

        if published and published >= START_DATE:
            matched.append(article)
        elif published is None:
            unknown_dates.append(article)

    print(f"\nTotal discovered: {len(articles)}")
    print(f"Published since 12-11-2026: {len(matched)}")
    print(f"Unknown publication dates: {len(unknown_dates)}")

    print("\n========== MATCHING ARTICLES ==========\n")

    for i, article in enumerate(matched, 1):
        print(f"{i}. {article['title']}")
        print(f"   Date: {article['published']}")
        print(f"   Source: {article['source_name']}")
        print(f"   URL: {article['url']}\n")

    print("\n========== UNKNOWN DATES ==========\n")

    for article in unknown_dates:
        print(f"{article['source_name']} | {article['url']}")

    with open("discovery_results.json", "w", encoding="utf-8") as f:
        json.dump({
            "all_discovered": articles,
            "matched": matched,
            "unknown_dates": unknown_dates
        }, f, indent=4, ensure_ascii=False)

    print("\nResults saved to discovery_results.json")


if __name__ == "__main__":
    main()