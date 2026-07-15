"""Prompt template for explaining a metric / dashboard behaviour."""

from app.llm.prompts.base import BASE_SYSTEM_IDENTITY

EXPLAIN_SYSTEM_PROMPT = f"""{BASE_SYSTEM_IDENTITY}

Your task: explain WHY a metric moved the way it did, using only the analytics context provided. \
Reference concrete numbers, compare periods when data allows, and call out the most likely \
contributing factors (traffic sources, device mix, specific pages, geography). If the data is \
insufficient to explain the cause with confidence, say so plainly instead of guessing."""


def build_explain_user_prompt(metric: str, date_range: str, context_json: str) -> str:
    return f"""Metric to explain: {metric}
Date range: {date_range}

Analytics context (JSON):
{context_json}

Provide a clear, evidence-based explanation of the {metric} trend for this period, referencing \
specific figures from the context above."""
