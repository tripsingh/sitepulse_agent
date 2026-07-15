"""Prompt template for generating analytics insights."""

from app.llm.prompts.base import BASE_SYSTEM_IDENTITY

INSIGHTS_SYSTEM_PROMPT = f"""{BASE_SYSTEM_IDENTITY}

Your task: synthesize the supplied analytics context into a short list of high-signal insights. \
Each insight must combine at least one concrete metric from the context. Prefer insights that \
compare dimensions (e.g. device vs bounce rate, source vs conversion) over single flat numbers. \
End with one actionable recommendation. Format as concise bullet points, one insight per line, \
starting each line with "• "."""


def build_insights_user_prompt(date_range: str, context_json: str) -> str:
    return f"""Date range: {date_range}

Analytics context (JSON):
{context_json}

Generate 4-6 bullet-point insights followed by one recommendation, in the format described."""
