"""
Tests for app.pipelines.news_ingestion.

All external dependencies (Event Registry API, MongoDB) are replaced with
lightweight mocks so these tests run without network access or optional packages.
"""
import sys
from pathlib import Path

# Ensure `app` is importable whether this file is run directly with
# `python test_news_ingestion.py` or via `pytest` from any working directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

# Import the module under test BEFORE any patch() calls so that
# `unittest.mock.patch` can resolve the dotted target correctly.
import app.pipelines.news_ingestion as news_ingestion_mod


# ---------------------------------------------------------------------------
# Sample data matching the Event Registry article shape
# ---------------------------------------------------------------------------

SAMPLE_ARTICLES = [
    {
        "url": "https://example.com/article/flood-surat",
        "title": "Flood warning for Surat GIDC industrial estate",
        "body": (
            "The Gujarat SDMA issued a flood warning for Surat. "
            "Textile factories in the shipping zone advised to halt."
        ),
        "dateTime": "2025-06-22T04:15:00Z",
        "source": {"title": "Times of India"},
        "lang": "eng",
        "sentiment": 0.1,
        "eventUri": "evt/123",
    },
    {
        "url": "https://example.com/article/irrelevant-cricket",
        "title": "Cricket team wins final",
        "body": "The national cricket team won the championship yesterday.",
        "dateTime": "2025-06-21T18:00:00Z",
        "source": {"title": "Sports Daily"},
        "lang": "eng",
        "sentiment": 0.8,
        "eventUri": "evt/456",
    },
]


def _bulk_result(upserted: int) -> MagicMock:
    m = MagicMock()
    m.upserted_count = upserted
    return m


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_ingest_news_inserts_relevant_articles():
    """
    Only supply-chain-relevant articles should produce upsert operations
    when store_irrelevant=False (the default).
    """
    mock_collection = MagicMock()
    mock_collection.bulk_write = AsyncMock(return_value=_bulk_result(1))

    with (
        patch.object(news_ingestion_mod, "fetch_latest_news",
                     AsyncMock(return_value=SAMPLE_ARTICLES)),
        patch.object(news_ingestion_mod, "news_articles", mock_collection),
    ):
        await news_ingestion_mod.ingest_news(store_irrelevant=False)

    mock_collection.bulk_write.assert_called_once()
    ops = mock_collection.bulk_write.call_args[0][0]
    # Only the flood article is supply-chain relevant
    assert len(ops) == 1


@pytest.mark.asyncio
async def test_ingest_news_stores_all_when_flag_set():
    """
    When store_irrelevant=True every fetched article should produce an
    upsert operation regardless of relevance classification.
    """
    mock_collection = MagicMock()
    mock_collection.bulk_write = AsyncMock(return_value=_bulk_result(2))

    with (
        patch.object(news_ingestion_mod, "fetch_latest_news",
                     AsyncMock(return_value=SAMPLE_ARTICLES)),
        patch.object(news_ingestion_mod, "news_articles", mock_collection),
    ):
        await news_ingestion_mod.ingest_news(store_irrelevant=True)

    mock_collection.bulk_write.assert_called_once()
    ops = mock_collection.bulk_write.call_args[0][0]
    assert len(ops) == 2


@pytest.mark.asyncio
async def test_ingest_news_handles_empty_response():
    """
    When the API returns no articles, ingest_news() should exit early
    without calling bulk_write at all.
    """
    mock_collection = MagicMock()
    mock_collection.bulk_write = AsyncMock()

    with (
        patch.object(news_ingestion_mod, "fetch_latest_news",
                     AsyncMock(return_value=[])),
        patch.object(news_ingestion_mod, "news_articles", mock_collection),
    ):
        await news_ingestion_mod.ingest_news()

    mock_collection.bulk_write.assert_not_called()
