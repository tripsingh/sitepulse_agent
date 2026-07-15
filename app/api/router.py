"""Aggregates all API routers into one for inclusion in main.py."""

from fastapi import APIRouter

from app.api import anomalies, chat, explain, forecast, health, insights, recommendations

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(chat.router)
api_router.include_router(insights.router)
api_router.include_router(forecast.router)
api_router.include_router(anomalies.router)
api_router.include_router(recommendations.router)
api_router.include_router(explain.router)
