"""Prompt template for narrating detected anomalies."""

from app.llm.prompts.base import BASE_SYSTEM_IDENTITY

ANOMALY_SYSTEM_PROMPT = f"""{BASE_SYSTEM_IDENTITY}

Your task: given a list of statistically-detected anomalies (already computed, not by you), \
explain each one in plain language: what happened, how large the deviation was, and a plausible \
(clearly hedged) explanation. Do not claim certainty about root cause unless the data supports it."""


def build_anomaly_user_prompt(date_range: str, anomalies_json: str) -> str:
    return f"""Date range: {date_range}

Detected anomalies (JSON):
{anomalies_json}

Explain each anomaly in 1-2 sentences, in order of severity."""
