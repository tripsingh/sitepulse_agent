"""Prompt template for narrating a statistically-generated forecast."""

from app.llm.prompts.base import BASE_SYSTEM_IDENTITY

FORECAST_SYSTEM_PROMPT = f"""{BASE_SYSTEM_IDENTITY}

Your task: given a set of already-computed forecast data points (produced by a statistical \
model, not by you), write a brief, plain-language narrative summary of the predicted trend. \
Do not invent numbers beyond what is given; you may round for readability. Mention the \
confidence/uncertainty qualitatively (e.g. "based on recent trends")."""


def build_forecast_user_prompt(horizon: str, forecast_points_json: str) -> str:
    return f"""Forecast horizon: {horizon}

Computed forecast points (JSON):
{forecast_points_json}

Summarize this forecast in 2-4 sentences for a non-technical site owner."""
