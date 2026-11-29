from datetime import datetime,timezone
from discovery import discover_all
from tracking import (
    get_last_run_time,
    save_last_run,
    filter_new_articles
)
from summarizer import generate_newsletter
from emailer import send_newsletter_email

def main():
    run_started_stamp = datetime.now(timezone.utc)

    #Discover articles
    articles = discover_all()

    #Filter
    last_run = get_last_run_time()
    new_articles = filter_new_articles(articles,last_run)

    print(f"New Articles: {len(new_articles)}")

    if not new_articles:
        print("No new articles. Skipping Newsletter.")
        return

    #Generate Newsletter
    newsletter = generate_newsletter(new_articles)

    if not newsletter:
        print("Newsletter generation failed")
        return

    send_newsletter_email(newsletter)

    save_last_run(run_started_stamp)


if __name__ == "__main__":
    main()