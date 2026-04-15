"""Tests for the Scraper agent."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from src.agents.scraper import scraper_node
from src.state import ResearchState, ScrapedItem


@pytest.fixture
def mock_search_client() -> MagicMock:
    client = MagicMock()
    client.search = AsyncMock(
        return_value={
            "results": [
                {
                    "title": "AI Agent Guide",
                    "url": "https://example.com/ai-agents",
                    "content": "Comprehensive guide to building AI agents in production.",
                    "score": 0.92,
                },
                {
                    "title": "LangGraph Tutorial",
                    "url": "https://example.com/langgraph",
                    "content": "Step by step tutorial for LangGraph multi-agent systems.",
                    "score": 0.88,
                },
            ]
        }
    )
    return client


@pytest.fixture
def mock_http_client() -> AsyncMock:
    response = MagicMock()
    response.status_code = 200
    response.text = "<html><head><title>Test</title></head><body><p>Scraped content here.</p></body></html>"
    client = AsyncMock()
    client.get = AsyncMock(return_value=response)
    return client


class TestScraperNode:
    async def test_searches_and_scrapes(
        self,
        empty_research_state: ResearchState,
        mock_search_client: MagicMock,
        mock_http_client: AsyncMock,
    ) -> None:
        state = {**empty_research_state, "plan": ["Search for AI agents"], "status": "scraping"}
        result = await scraper_node(
            state,
            search_client=mock_search_client,
            http_client=mock_http_client,
        )
        assert "scraped_data" in result
        assert len(result["scraped_data"]) > 0
        assert all(isinstance(item, ScrapedItem) for item in result["scraped_data"])

    async def test_sets_status_to_analyzing(
        self,
        empty_research_state: ResearchState,
        mock_search_client: MagicMock,
        mock_http_client: AsyncMock,
    ) -> None:
        state = {**empty_research_state, "plan": ["Search"], "status": "scraping"}
        result = await scraper_node(
            state,
            search_client=mock_search_client,
            http_client=mock_http_client,
        )
        assert result["status"] == "analyzing"

    async def test_handles_search_failure(
        self,
        empty_research_state: ResearchState,
        mock_http_client: AsyncMock,
    ) -> None:
        failing_client = MagicMock()
        failing_client.search = AsyncMock(side_effect=ConnectionError("API down"))
        state = {**empty_research_state, "plan": ["Search"], "status": "scraping"}
        result = await scraper_node(
            state,
            search_client=failing_client,
            http_client=mock_http_client,
        )
        assert len(result.get("errors", [])) > 0
        assert result["errors"][-1].agent == "scraper"

    async def test_appends_to_existing_data(
        self,
        sample_scraped_item: ScrapedItem,
        mock_search_client: MagicMock,
        mock_http_client: AsyncMock,
    ) -> None:
        state: ResearchState = {
            "query": "test", "plan": ["Search more"],
            "scraped_data": [sample_scraped_item], "analysis": [],
            "report": None, "errors": [], "iteration": 1, "status": "scraping",
        }
        result = await scraper_node(
            state,
            search_client=mock_search_client,
            http_client=mock_http_client,
        )
        assert len(result["scraped_data"]) > 1
