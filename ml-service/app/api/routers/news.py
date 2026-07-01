from fastapi import APIRouter, HTTPException
from app.crud.news_crud import get_articles_for_event

router = APIRouter()

@router.get("/events/{event_uri}/articles")
async def fetch_event_articles(event_uri: str):
    articles = await get_articles_for_event(event_uri)
    
    if not articles:
        raise HTTPException(status_code=404, detail="No articles found for this event")
        
    return {"event_uri": event_uri, "count": len(articles), "articles": articles}