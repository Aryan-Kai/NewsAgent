from discovery import discover_all
from tracking import get_last_run_time, filter_new_articles,save_last_run
from summarizer import generate_newsletter
from datetime import datetime,timezone

run_started_stamp = datetime.now(timezone.utc)
articles = discover_all()
last_run = get_last_run_time()
new_articles = filter_new_articles(
    articles,
    last_run
)

print("\n--- Tracking Summary ---")
print(f"Last run: {last_run}")
print(f"Lookback: {(run_started_stamp - last_run).days} days")
print(f"Discovered: {len(articles)}")
print(f"New articles: {len(new_articles)}")

for article in new_articles:
    print(
        article["published_date"],
        article["title"],
        article["url"]
    )

newsletter = generate_newsletter(new_articles)

print(newsletter)

save_last_run(run_started_stamp)