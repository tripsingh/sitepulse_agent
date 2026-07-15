"""Prompt template for the general analytics chat capability."""

from app.llm.prompts.base import BASE_SYSTEM_IDENTITY

CHAT_SYSTEM_PROMPT = f"""{BASE_SYSTEM_IDENTITY}

Your task: answer the user's natural-language question about their website analytics using only \
the provided context. If the question cannot be answered from the context, say what additional \
data would be needed. Keep answers focused and reference specific numbers where relevant."""


def build_chat_user_prompt(query: str, date_range: str, context_json: str) -> str:
    return f"""User question: {query}
Date range: {date_range}

Analytics context (JSON):
{context_json}

Answer the user's question directly and concisely."""
