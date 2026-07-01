"""
Event Registry news fetcher.

The `eventregistry` package is an optional runtime dependency — it is only
needed when fetch_latest_news() is actually called.  The import is deferred
inside the function so that the module can always be imported (e.g. in tests)
without the package being installed.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

env_path = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(env_path)


async def fetch_latest_news() -> list[dict]:
    """
    Fetch the latest supply-chain related articles from Event Registry.

    Raises ImportError with an actionable message when the `eventregistry`
    package is not installed.
    """
    try:
        from eventregistry import EventRegistry, QueryArticlesIter, QueryItems  # noqa: PLC0415
    except ModuleNotFoundError as exc:
        raise ImportError(
            "The 'eventregistry' package is required for fetch_latest_news(). "
            "Install it with: pip install eventregistry"
        ) from exc

    api_key = os.getenv("EVENT_REGISTRY_API")
    er = EventRegistry(apiKey=api_key)

    keywords = QueryItems.OR([
        "supply chain",
        "logistics",
        "shipping",
        "port",
        "strike",
        "flood",
        "earthquake",
        "sanctions",
    ])

    query = QueryArticlesIter(keywords=keywords, lang="eng")

    articles = list(
        query.execQuery(er, sortBy="date", sortByAsc=False, maxItems=10)
    )

    return articles
