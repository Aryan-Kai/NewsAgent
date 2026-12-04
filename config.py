import os
import json
from dotenv import load_dotenv

load_dotenv()

raw_models= os.getenv("GEMINI_MODELS","[]")
GEMINI_MODELS= json.loads(raw_models)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY")
RESEND_API_KEY = os.getenv("RESEND_API_KEY")

MY_EMAIL = os.getenv("MY_EMAIL")
SENDER_EMAIL = os.getenv("SENDER_EMAIL")

TARGET_SITES = [
    {
        "name": "Google Developers Blog",
        "url": "https://developers.googleblog.com/",
        "feed_urls": [
            "https://developers.googleblog.com/feeds/posts/default?alt=rss"
        ],
        "use_sitemap":False,
        "enabled": False
    },
    {
        "name": "Android Developers Blog",
        "url": "https://developer.android.com/blog",
        "feed_urls": [
            "https://developer.android.com/static/blog/atom.xml"
        ],
        "use_sitemap":False,
        "enabled": True
    },
    {
        "name": "Google Android",
        "url": "https://blog.google/products-and-platforms/platforms/android/",
        "feed_urls": [
            "https://blog.google/products/android/rss/"
        ],
        "use_sitemap":False,
        "enabled": True
    },
    {
        "name": "NVIDIA",
        "url": "https://developer.nvidia.com/blog/",
        "feed_urls":["https://developer.nvidia.com/blog/feed"],
        "use_sitemap":False,
        "enabled":True
    },
    {
        "name": "LLvM",
        "url": "https://blog.llvm.org/index.xml",
        "feed_urls":["https://blog.llvm.org/index.xml"],
        "use_sitemap":False,
        "enabled":True
    }
]