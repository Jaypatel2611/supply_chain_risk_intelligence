# import os
# from contextlib import asynccontextmanager
# from dotenv import load_dotenv

# load_dotenv()

# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware

# from app.models import load_all_models
# from app.api import classify, ner, embed, match, score, health
# from app.pipelines import news_pipeline


# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     """Load all ML models at startup — once, not per request."""
#     print("🚀 SCRIP ML Service starting...")
#     load_all_models()
#     yield
#     print("🛑 SCRIP ML Service shutting down.")


# app = FastAPI(
#     title="SCRIP ML Service",
#     description="NLP pipeline: news classification, NER, embedding, supplier matching, risk scoring.",
#     version="1.0.0",
#     lifespan=lifespan,
# )

# # CORS — only allow Node.js server (internal service)
# node_url = os.getenv("NODE_SERVER_URL", "http://localhost:5000")
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=[node_url],
#     allow_methods=["GET", "POST"],
#     allow_headers=["*"],
# )

# # ── Mount routers ──────────────────────────────────────────────────────────────
# app.include_router(health.router, tags=["health"])
# app.include_router(classify.router, prefix="/classify", tags=["classify"])
# app.include_router(ner.router, prefix="/ner", tags=["ner"])
# app.include_router(embed.router, prefix="/embed", tags=["embed"])
# app.include_router(match.router, prefix="/match", tags=["match"])
# app.include_router(score.router, prefix="/score", tags=["score"])
# app.include_router(news_pipeline.router, prefix="/pipeline", tags=["pipeline"])


from contextlib import asynccontextmanager

from fastapi import FastAPI
from app.routers import models

from app.database import client
from app.api.health import router as health_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await client.admin.command("ping")
        print("MongoDB Connected")
    except Exception as e:
        print(f"MongoDB Connection Failed: {e}")

    yield

    if client:
        client.close()
        print("MongoDB Closed")


app = FastAPI(
    title="SCRIP ML Service",
    lifespan=lifespan
)

# Register routes
app.include_router(
    health_router,
    prefix="/api/v1",
    tags=["Health"]
)

app.include_router(
    models.router, 
    prefix="/api/v1", 
    tags=["models"]
)

app.include_router(
    models.router, 
    prefix="/api/v1", 
    tags=["nlp"]
)

@app.get("/")
async def root():
    return {
        "status": "running"
    }

