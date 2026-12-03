import time
from google import genai
from config import GEMINI_API_KEY,GEMINI_MODELS

client = genai.Client(api_key=GEMINI_API_KEY)

RETRYABLE_ERRORS = {429,500,503,504}

def get_available_models():
    print("\nChecking available Gemini models...")

    avaiable = {}
    if isinstance(GEMINI_MODELS, str):
        raise TypeError("GEMINI_MODELS must be a Python list, not a string")

    print("Configured models:", GEMINI_MODELS)


    for model in client.models.list():
        name = model.name.removeprefix("models/")
        actions = getattr(model,"supported_actions",None) or []

        avaiable[name] = actions

    return avaiable

def generate_newsletter(articles):
    if not articles:
        return "No new articles found."

    article_data = []

    for index,article in enumerate(articles,1):
        article_data.append(f"""
        Article {index}
        Title: {article.get('title')}
        Source: {article.get('source')}
        Published: {article.get('published_date')}
        URL: {article.get('url')}
        Description: {article.get('summary', '')} 
        """
        )

    prompt = f"""
    You are a technology newsletter editor.
    
    Create a concise developer-focused newsletter
    from the following articles.
    
    Instructions:
    1. Summarise each article in 2-3 sentences.
    2. Preserve technical details and important announcements.
    3. Explain why each article matters to developers.
    4. Group related articles where appropriate.
    5. Include the original article URL.
    6. Do not invent information not present in the input.
    7. Avoid repeating similar information.
    
    Return clean, well-structured Markdown.
    
    ARTICLES:
    {"".join(article_data)}
    """

    available = get_available_models()

    for model_name in GEMINI_MODELS:
        actions = available.get(model_name)

        if actions is None:
            print(f"Skipping {model_name}:unavailable")
            continue

        if "generateContent" not in actions:
            print(f"Skipping {model_name}:unsupported generation")

        print(f"\nTrying Gemini model: {model_name}")

        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt
                )
                if not response.text:
                    raise RuntimeError("Empty respponse from model")

                print(f"Newsletter generated using: {model_name}")
                return response.text
            
            except Exception as error:
                status = (
                    getattr(error,"code",None) or getattr(error,"status_code",None)
                )

                print(f"{model_name} failed: {error}")

                if status in RETRYABLE_ERRORS and attempt == 0:
                    print("Temporary error. Retrying in 5 seconds:")
                    time.sleep(5)
                    continue

                break

    raise RuntimeError("All configured Gemini models failed. Newsletter not generated.")
