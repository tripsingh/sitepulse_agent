# SitePulse AI Microservice (MS2)

A production-ready, LangGraph-orchestrated **Analytics Agent** for SitePulse — a privacy-first
web analytics platform. This service analyzes aggregated analytics data pulled from Tinybird
and returns AI-generated chat answers, insights, forecasts, anomaly reports, recommendations,
and metric explanations.

> **Scope boundary:** This service NEVER receives raw analytics events, NEVER authenticates
> end users, and NEVER writes analytics data. It only reads aggregated analytics from Tinybird
> and reasons over it.

---

## 1. Architecture Overview

```
Next.js Dashboard
      ↓
Dashboard Service (Node.js)
      ↓
FastAPI AI Service  (THIS PROJECT)
      ↓
Tinybird (ClickHouse)
```

Internally, the service follows clean architecture with strict layering:

```
API layer (FastAPI routes)
      ↓
Service layer (business logic, orchestration)
      ↓
Agent layer (ONE LangGraph Analytics Agent)
      ↓
Tools layer (Insights / Forecast / Anomaly / Recommendation / Chat / Tinybird)
      ↓
Clients layer (Tinybird HTTP client, LLM client)
```

Key principles:

- **One agent, many tools.** There is exactly one LangGraph agent — the Analytics Agent.
  Every capability (chat, insights, forecast, anomalies, recommendations, explain) is a
  *tool* invoked by that single agent, not a separate agent.
- **Routes are thin.** All business logic lives in the service layer; routes only validate
  input, call a service, and wrap the result in the standard response envelope.
- **Single source of truth for Tinybird access.** Only `app/clients/tinybird_client.py`
  makes HTTP calls to Tinybird.
- **Pluggable algorithms.** Forecasting and anomaly detection are implemented behind
  strategy interfaces so today's simple statistical methods can be swapped for Prophet /
  ML models later without touching callers.

---

## 2. LangGraph Workflow

The Analytics Agent graph (`app/agent/graph/analytics_graph.py`) is a linear `StateGraph`:

```
User Query
   ↓
Intent Detection Node        -- classifies chat/insights/forecast/anomaly/recommendation/explain
   ↓
Context Builder Node         -- fetches the analytics snapshot from Tinybird via Tinybird Tool
   ↓
Tool Selection Node          -- maps the detected intent to a concrete tool name
   ↓
Execute Tool Node            -- invokes the selected tool with the built context
   ↓
Response Generation Node     -- shapes tool output into response_text / response_data
   ↓
Return Response
```

Each node has a single responsibility and reads/writes a shared `AgentState` TypedDict
(`app/agent/state.py`). Endpoint-specific services (e.g. `ForecastService`) can pre-set the
`intent` before invoking the graph, letting `POST /ai/chat` alone rely on automatic intent
classification from free text.

### Extending the graph

To add a new capability:

1. Add a new `Intent` value in `app/agent/intents.py` (+ keywords, if it should be reachable
   from free-text chat).
2. Implement a new Tool class in `app/agent/tools/`.
3. Register the tool in `TOOL_REGISTRY` in `app/agent/nodes/execute_tool_node.py`.
4. Map the new intent to the tool name in `app/agent/nodes/tool_selection_node.py`.
5. (Optional) Add a new Service + API route if it needs its own endpoint.

No other node needs to change — the graph topology stays identical.

---

## 3. Folder Structure

```
app/
├── api/                  # FastAPI routers (thin, one file per endpoint group)
│   ├── chat.py
│   ├── insights.py
│   ├── forecast.py
│   ├── anomalies.py
│   ├── recommendations.py
│   ├── explain.py
│   ├── health.py
│   └── router.py         # aggregates all routers
├── agent/
│   ├── analytics_agent.py   # facade over the compiled LangGraph graph
│   ├── state.py             # AgentState TypedDict
│   ├── intents.py           # Intent enum + keyword heuristics
│   ├── graph/
│   │   └── analytics_graph.py
│   ├── nodes/                # one file per graph node
│   │   ├── intent_detection_node.py
│   │   ├── context_builder_node.py
│   │   ├── tool_selection_node.py
│   │   ├── execute_tool_node.py
│   │   └── response_generation_node.py
│   └── tools/                 # one file per tool
│       ├── tinybird_tool.py
│       ├── insights_tool.py
│       ├── forecast_tool.py
│       ├── anomaly_tool.py
│       ├── recommendation_tool.py
│       └── chat_tool.py
├── clients/
│   └── tinybird_client.py   # ONLY place that talks to Tinybird
├── services/                # business logic, one per capability
│   ├── analytics_service.py
│   ├── insight_service.py
│   ├── forecast_service.py
│   ├── anomaly_service.py
│   ├── recommendation_service.py
│   └── llm_service.py
├── llm/
│   ├── llm_client.py         # LangChain ChatOpenAI wrapper w/ retries
│   └── prompts/              # one prompt module per capability
│       ├── base.py
│       ├── chat_prompt.py
│       ├── explain_prompt.py
│       ├── insights_prompt.py
│       ├── forecast_prompt.py
│       ├── anomaly_prompt.py
│       └── recommendations_prompt.py
├── models/
│   └── analytics.py          # typed domain models (DashboardSnapshot, etc.)
├── schemas/
│   ├── common.py             # APIResponse envelope
│   └── requests.py           # request/query param schemas
├── middleware/
│   ├── exception_handler.py  # central exception handling
│   └── request_context.py    # request-id + timing middleware
├── config/
│   ├── settings.py           # env-var driven settings
│   └── logging_config.py     # structured logging setup
├── utils/
│   ├── exceptions.py         # exception hierarchy
│   ├── retry.py               # generic async retry decorator
│   └── responses.py           # response envelope builder
└── main.py                    # FastAPI app factory + lifespan
```

---

## 4. Tool Descriptions

| Tool | Responsibility | Notes |
|---|---|---|
| **Tinybird Tool** | Fetches dashboard metrics, top pages, referrers, countries, devices, browsers, time series, visitor counts via the Tinybird client. | Only tool that touches Tinybird. |
| **Insights Tool** | Combines multiple metrics into human-readable, bulleted insights + one recommendation. | Computes deterministic highlights, then narrates via LLM. |
| **Forecast Tool** | Predicts future traffic for `tomorrow` / `next_week` / `next_month`. | Uses a pluggable `ForecastStrategy`; ships with `SimpleMovingAverageStrategy`; ready for a `ProphetForecastStrategy` later. |
| **Anomaly Tool** | Detects traffic spikes/drops/unusual behaviour. | Uses a pluggable `AnomalyDetectionStrategy`; ships with `ZScoreThresholdStrategy`; ready for ML-based detectors later. |
| **Recommendation Tool** | Generates actionable, rule-based recommendations (mobile optimization, bounce-rate fixes, content publishing, etc.), enriched with LLM rationale. | Rule thresholds are simple class constants, easy to tune or replace. |
| **Chat Tool** | Answers free-form analytics questions and explains specific metric movements, grounded in fetched context. | Backs both `POST /ai/chat` (CHAT/EXPLAIN intents) and `GET /ai/explain`. |

---

## 5. API Documentation

All endpoints return the standard envelope:

```json
{
  "success": true,
  "message": "...",
  "data": {},
  "metadata": {
    "request_id": "...",
    "site_id": "...",
    "range": "...",
    "generated_at": "..."
  }
}
```

### `POST /ai/chat`
General analytics assistant (auto-detects intent from free text).

```json
// Request
{
  "site_id": "site_123",
  "query": "Why did traffic decrease yesterday?",
  "range": "last_7d"
}
```

### `GET /ai/insights?site_id=...&range=last_7d`
Generate analytics insights (bullet highlights + narrative + recommendation).

### `GET /ai/forecast?site_id=...&horizon=tomorrow&range=last_30d`
Forecast traffic. `horizon` ∈ `{tomorrow, next_week, next_month}`.

### `GET /ai/anomalies?site_id=...&range=last_7d`
Detect traffic spikes/drops/unusual behaviour, with severity + confidence.

### `GET /ai/recommendations?site_id=...&range=last_7d`
Generate actionable, rule-based recommendations enriched with rationale.

### `GET /ai/explain?site_id=...&metric=traffic&range=last_7d`
Explain why a specific metric moved the way it did.

### `GET /health`
Liveness/readiness probe.

Interactive OpenAPI docs are available at `/docs` once the service is running.

---

## 6. Request Flow

1. Dashboard Service calls one of the `/ai/*` endpoints.
2. The FastAPI route validates input via a Pydantic schema and delegates to a **Service**.
3. The Service calls `AnalyticsAgent.ainvoke(...)`, optionally pre-setting the `intent`.
4. The compiled **LangGraph** graph runs its five nodes in order (see workflow above).
5. The Service maps the resulting `AgentState` into `{message, data, errors}`.
6. The route wraps that into the standard `APIResponse` envelope and returns JSON.

---

## 7. AI Flow

1. **Intent Detection** — keyword heuristics classify the query into one of six intents
   (chat, insights, forecast, anomaly, recommendation, explain). Endpoint-specific services
   bypass this by setting the intent explicitly.
2. **Context Building** — the Tinybird Tool fetches a `DashboardSnapshot` (summary, time
   series, top pages, referrers, countries, devices, browsers) for the requested site/range.
3. **Tool Selection** — the intent is mapped to a concrete tool name.
4. **Tool Execution** — the selected tool runs its own logic (rule-based / statistical) and,
   where relevant, calls the LLM to produce a grounded natural-language narrative using a
   dedicated prompt template. The LLM is always given real computed data — it is never asked
   to invent numbers.
5. **Response Generation** — the tool's output becomes `response_text` (headline message) and
   `response_data` (structured payload) on the final state.

---

## 8. Setup Instructions

### Local (Python)

```bash
cd sitepulse-ai
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# then edit .env with your OPENAI_API_KEY and TINYBIRD_TOKEN

uvicorn app.main:app --reload --port 8000
```

Visit `http://localhost:8000/docs` for interactive API docs.

### Docker

```bash
docker build -t sitepulse-ai .
docker run --env-file .env -p 8000:8000 sitepulse-ai
```

### Required Environment Variables

| Variable | Description |
|---|---|
| `OPENAI_API_KEY` | API key for the LLM provider |
| `TINYBIRD_HOST` | Tinybird API host (e.g. `https://api.tinybird.co`) |
| `TINYBIRD_TOKEN` | Tinybird auth token |
| `MODEL_NAME` | Chat model name (default `gpt-4o-mini`) |
| `LOG_LEVEL` | Logging verbosity (default `INFO`) |
| `TIMEOUT` | HTTP/LLM timeout in seconds (default `15`) |

---

## 9. README Summary

This microservice is the **only** AI component of SitePulse. It exposes a single LangGraph
Analytics Agent through REST endpoints, reads exclusively from Tinybird, and never touches
raw analytics events or user authentication. It is designed so that:

- New AI capabilities are added as **tools**, not new agents.
- Forecasting and anomaly detection algorithms can be upgraded (e.g. to Prophet or an ML
  model) by swapping a strategy class — no changes to nodes, services, or routes required.
- All business logic lives in the **service layer**, keeping routes and the agent graph thin
  and testable.

---

## 10. Extension Guide — Adding a Future Tool

Example: adding a **"Segment Comparison" tool** that compares two visitor segments.

1. **Model** (optional): add any new domain types to `app/models/analytics.py`.
2. **Prompt**: create `app/llm/prompts/segment_comparison_prompt.py` with a system prompt and
   a `build_segment_comparison_user_prompt(...)` function.
3. **Tool**: create `app/agent/tools/segment_comparison_tool.py` implementing a `run(...)`
   method that takes context (+ any extra params) and returns a JSON-able dict, following the
   same pattern as `insights_tool.py`.
4. **Intent**: add `SEGMENT_COMPARISON = "segment_comparison"` to `Intent` in
   `app/agent/intents.py`, with optional trigger keywords.
5. **Wire into the graph**:
   - Register a handler in `TOOL_REGISTRY` (`app/agent/nodes/execute_tool_node.py`).
   - Map the new intent to `"segment_comparison_tool"` in
     `app/agent/nodes/tool_selection_node.py`.
   - Add a case in `_extract_text(...)` in `response_generation_node.py`.
6. **Service**: create `app/services/segment_comparison_service.py` that calls
   `AnalyticsAgent.ainvoke(..., intent=Intent.SEGMENT_COMPARISON, ...)`.
7. **Route**: add `GET /ai/segment-comparison` in `app/api/segment_comparison.py` and register
   it in `app/api/router.py`.

No existing node, tool, or route needs to change — this is what keeps the single Analytics
Agent easy to extend indefinitely.
