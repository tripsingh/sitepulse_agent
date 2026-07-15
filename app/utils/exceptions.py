"""Custom exception hierarchy for the AI microservice."""


class AppError(Exception):
    """Base class for all application-specific errors."""

    status_code: int = 500
    error_code: str = "internal_error"

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.message = message
        if status_code is not None:
            self.status_code = status_code


class TinybirdClientError(AppError):
    status_code = 502
    error_code = "tinybird_error"


class TinybirdTimeoutError(AppError):
    status_code = 504
    error_code = "tinybird_timeout"


class LLMError(AppError):
    status_code = 502
    error_code = "llm_error"


class LLMTimeoutError(AppError):
    status_code = 504
    error_code = "llm_timeout"


class InvalidRequestError(AppError):
    status_code = 400
    error_code = "invalid_request"


class ToolExecutionError(AppError):
    status_code = 500
    error_code = "tool_execution_error"


class AgentError(AppError):
    status_code = 500
    error_code = "agent_error"
