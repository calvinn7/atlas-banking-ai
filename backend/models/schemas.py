"""Pydantic models for API request / response payloads."""

from pydantic import BaseModel, Field
from typing import Optional


class ChatMessage(BaseModel):
    """A single message in the conversation history."""
    role: str = Field(..., description="'user' or 'assistant'")
    content: str = Field(..., description="Message text")


class ChatRequest(BaseModel):
    """Incoming chat request from the frontend."""
    message: str = Field(..., min_length=1, max_length=2000)
    conversation_id: Optional[str] = Field(default=None)
    account_id: Optional[str] = Field(default=None, description="Active account context")
    history: list[ChatMessage] = Field(default_factory=list, max_length=50)


class SSEEvent(BaseModel):
    """Server-Sent Event payload."""
    type: str  # status | tool_call | tool_result | token | done | error
    content: Optional[str] = None
    name: Optional[str] = None
    args: Optional[dict] = None
    result: Optional[dict] = None
    full_response: Optional[str] = None
