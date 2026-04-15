# Multi-Agent Research System

A production-grade multi-agent research system using LangGraph with a Supervisor pattern. Three specialized agents (Web Scraper, Data Analyst, Report Writer) collaborate to produce structured research reports from any topic.

## Architecture

```
START -> Supervisor -> {Scraper, Analyst, Writer} -> Supervisor -> END
```

- **Supervisor** plans research tasks, dispatches agents, aggregates results
- **Web Scraper** searches Tavily + scrapes URLs for content
- **Data Analyst** extracts insights from scraped data
- **Report Writer** synthesizes insights into structured reports

## Production Patterns

- Retry with exponential backoff + jitter
- Circuit breaker with fallback
- Pydantic schema validation on all outputs
- Quality scoring on generated reports
- Max iteration guard against infinite loops

## Quick Start

```bash
# Clone and install
git clone https://github.com/eightlabs08/multi-agent-research.git
cd multi-agent-research
pip install -e ".[dev]"

# Set environment variables
cp .env.example .env
# Edit .env with your API keys

# Run tests
make test

# Start server
make run
```

## API

```bash
# Health check
curl http://localhost:8000/health

# Run research
curl -X POST http://localhost:8000/research \
  -H "Content-Type: application/json" \
  -d '{"query": "AI agents market analysis 2026"}'
```

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Orchestration | LangGraph |
| LLM (Supervisor) | Claude Sonnet 4.6 |
| LLM (Workers) | Claude Haiku 4.5 |
| Web Search | Tavily API |
| Schema Validation | Pydantic v2 |
| API Server | FastAPI |
| Testing | pytest (100% coverage) |

## License

MIT
