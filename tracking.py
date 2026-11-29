import json
from pathlib import Path
from datetime import datetime,timedelta,timezone

LAST_RUN_FILE = Path("last_run.json")
INITIAL_LOOKBACK_DAYS = 20

def get_last_run_time():
    if not LAST_RUN_FILE.exists():
        return datetime.now(timezone.utc) - timedelta(days=INITIAL_LOOKBACK_DAYS)

    with LAST_RUN_FILE.open("r",encoding="utf-8") as file:
        data = json.load(file)

    value = datetime.fromisoformat(
        data["last_run"].replace("Z","+00:00")
    )

    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)

    return value.astimezone(timezone.utc)


def filter_new_articles(articles,last_run):
    new_articles = []
    for article in articles:
        date_value = article.get("published_date")

        if not date_value:
            continue

        try:
            published = datetime.fromisoformat(
                date_value.replace("Z","+00:00")
            )

            if published.tzinfo is None:
                published = published.replace(tzinfo=timezone.utc)

            if published.astimezone(timezone.utc) > last_run:
                new_articles.append(article)

        except (ValueError,TypeError):
            continue

    return new_articles


def save_last_run(timestamp):
    data = {
        "last_run":timestamp.astimezone(timezone.utc).isoformat()
    }

    with LAST_RUN_FILE.open("w",encoding="utf-8") as file:
        json.dump(data,file,indent=4)