"""
SitePulse AI Microservice (MS2) entrypoint.

This service ONLY analyzes analytics data fetched from Tinybird. It never
receives raw analytics events, never authenticates end users, and never
writes analytics data. It exposes a single LangGraph-orchestrated
Analytics Agent through a set of REST endpoints.
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.config.logging_config import configure_logging, get_logger
from app.config.settings import settings
from app.middleware.exception_handler import register_exception_handlers
from app.middleware.request_context import RequestContextMiddleware

configure_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup / graceful shutdown hooks."""
    logger.info("Starting %s v%s (env=%s)", settings.APP_NAME, settings.APP_VERSION, settings.ENV)
    # Warm up the compiled LangGraph graph so the first request isn't slow.
    from app.agent.graph.analytics_graph import get_analytics_graph

    get_analytics_graph()
    logger.info("Analytics Agent graph compiled and ready")

    yield

    logger.info("Shutting down %s gracefully", settings.APP_NAME)


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=(
            "SitePulse AI Microservice: a single LangGraph-orchestrated "
            "Analytics Agent providing chat, insights, forecasting, anomaly "
            "detection, recommendations, and metric explanations."
        ),
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(RequestContextMiddleware)

    register_exception_handlers(app)

    app.include_router(api_router)

    return app


app = create_app()
