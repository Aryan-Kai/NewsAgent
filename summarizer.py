from google import genai
from config import GEMINI_API_KEY,GEMINI_MODEL

client = genai.Client(api_key=GEMINI_API_KEY)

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

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt
    )

    return response.text