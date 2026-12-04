# Newsletter AI Agent

An automated, AI-powered technology newsletter that discovers the latest articles from selected tech blogs, filters newly published content, generates concise developer-focused summaries using Google Gemini, and delivers them directly via email.

## Features

- **RSS-based Discovery:** Fetches articles from configured technology blogs.
- **New Article Tracking:** Avoids sending previously processed articles using `last_run.json`.
- **AI Summarization:** Uses Google Gemini with automatic model fallback.
- **Email Delivery:** Converts the generated newsletter into HTML and sends it using Resend.
- **Automated Scheduling:** Runs twice daily using GitHub Actions.
- **Manual Execution:** Supports manual workflow triggers.

## Current Sources

- [Android Developers Blog](https://developer.android.com/blog)
- [Google Android](https://blog.google/products-and-platforms/platforms/android/)

Sources can be enabled, disabled, or modified in `config.py`.

## Tech Stack

- Python 3.12+
- Google Gemini API (`google-genai`)
- Feedparser
- Resend Email API
- GitHub Actions

## Project Structure

```text
NewsAgent/
├── .github/
│   └── workflows/
│       └── newsletter.yml
├── config.py
├── discovery.py
├── tracking.py
├── summarizer.py
├── emailer.py
├── main.py
├── last_run.json
├── requirements.txt
├── .env
└── README.md
```

## Requirements

- Python 3.12 or newer
- Google AI Studio API key
- Resend API key and verified sending domain
- GitHub repository (for automated execution)

## Installation & Setup

**1. Clone the repository**

```bash
git clone <YOUR_REPOSITORY_URL>
cd NewsAgent
```

**2. Create a virtual environment**

```bash
python -m venv venv
```

Activate it:

Windows:

```bash
venv\Scripts\activate
```

Linux/macOS:

```bash
source venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure environment variables**

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
RESEND_API_KEY=your_resend_api_key
MY_EMAIL=your_recipient_email
SENDER_EMAIL=your_verified_sender_email

FIRECRAWL_API_KEY=your_firecrawl_api_key
```

`FIRECRAWL_API_KEY` is optional for the current RSS-based pipeline.

Never commit `.env` or expose API keys publicly.

**5. Configure Gemini models**

In `.env`, configure the model fallback priority using JSON format:

```env
GEMINI_MODELS='["gemini-4-hydrogen","gemini-3.8-flash","gemini-3.6-flash","gemini-3.5-flash-lite"]'
```

For GitHub Actions, add the same JSON array as the `GEMINI_MODELS` repository secret, but **without the surrounding single quotes**.

The agent checks model availability and attempts generation using the configured priority order.

## Run Locally

```bash
python main.py
```

Pipeline execution:

```text
Discover Articles
       ↓
Filter New Articles
       ↓
Check Available Gemini Models
       ↓
Generate Newsletter
       ↓
Convert Markdown to HTML
       ↓
Send Email using Resend
       ↓
Update last_run.json
```

## Article Tracking

`last_run.json` stores the timestamp of the last successful newsletter run.

- Only articles published after the stored timestamp are considered.
- The timestamp is updated only after successful email delivery.
- If no new articles are found, the newsletter is skipped.
- For initial testing, the timestamp can be adjusted to an earlier date to include older articles.

## GitHub Actions Automation

The project supports automated execution twice daily:

| Schedule | Time (IST) |
| -------- | ---------- |
| Morning  | 9:00 AM    |
| Evening  | 6:00 PM    |

To enable automation:

1. Push the project to GitHub.

2. Open **Settings → Secrets and variables → Actions**.

3. Add these repository secrets:

   - `GEMINI_API_KEY`
   - `RESEND_API_KEY`
   - `MY_EMAIL`
   - `SENDER_EMAIL`
   - `FIRECRAWL_API_KEY` (if needed)
   - `GEMINI_MODELS` (JSON array without surrounding single quotes)

4. Under **Settings → Actions → General → Workflow permissions**, enable **Read and write permissions**.

5. Ensure the workflow file is present on the repository's default branch.

The workflow also supports manual execution through:

**GitHub → Actions → Newsletter Agent → Run workflow**

GitHub Actions commits updated `last_run.json` back to the repository so subsequent runs continue from the correct timestamp.

## Notes

- Gemini model availability and service capacity can vary.
- Automatic fallback helps handle unavailable models and temporary API errors.
- GitHub scheduled workflows may occasionally experience execution delays.
- Keep API keys in environment variables or GitHub Secrets, never in source code.

---

**Built to automate technology discovery and stay updated with the latest developer ecosystem developments.**
