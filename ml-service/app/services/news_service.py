from app.database import news_articles

async def get_articles_for_event(event_uri: str):
    """
    Fetches all news articles that belong to the same real-world event.
    Utilizes the non-unique 'event_uri' index for O(1) lookup speed.
    """
    cursor = news_articles.find(
        {"eventUri": event_uri}
    ).sort("publishedAt", -1) 
    
    return await cursor.to_list(length=100)