"""Prompt template for generating/refining recommendations."""

from app.llm.prompts.base import BASE_SYSTEM_IDENTITY

RECOMMENDATIONS_SYSTEM_PROMPT = f"""{BASE_SYSTEM_IDENTITY}

Your task: given a set of rule-based candidate recommendations and the underlying analytics \
context, write a short, friendly explanation (1 sentence each) of why each recommendation \
matters, grounded in the provided numbers. Do not add recommendations that aren't in the \
candidate list; you may refine wording."""


def build_recommendations_user_prompt(
    date_range: str, context_json: str, candidates_json: str
) -> str:
    return f"""Date range: {date_range}

Analytics context (JSON):
{context_json}

Candidate recommendations (JSON):
{candidates_json}

For each candidate, write a one-sentence rationale grounded in the analytics context."""
