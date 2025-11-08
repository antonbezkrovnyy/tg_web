"""Pydantic models for API."""

from typing import Any

from pydantic import BaseModel, Field


class ExpertComment(BaseModel):
    """Structured expert commentary."""

    problem_analysis: str
    common_mistakes: list[str]
    best_practices: list[str]
    actionable_insights: list[str]
    learning_resources: list[str]


class DiscussionSummary(BaseModel):
    """Summary information for discussion list."""

    id: str
    topic: str
    chat: str
    date: str
    priority: str
    complexity: int = Field(ge=1, le=5)
    sentiment: str
    practical_value: int = Field(ge=1, le=10)
    participant_count: int
    message_count: int
    keywords: list[str]


class DiscussionDetail(DiscussionSummary):
    """Full discussion information including expert comment."""

    summary: str
    participants: list[str]
    expert_comment: ExpertComment
    message_links: list[str]


class DiscussionListResponse(BaseModel):
    """Response for discussion list endpoint."""

    total: int
    page: int
    per_page: int
    discussions: list[DiscussionSummary]


class StatsResponse(BaseModel):
    """Response for statistics endpoint."""

    total_discussions: int
    total_chats: int
    date_range: dict[str, str]
    by_priority: dict[str, int]
    by_complexity: dict[str, int]
    avg_participants: float
    avg_messages: float
    avg_practical_value: float


class ChatListResponse(BaseModel):
    """Response for chat list endpoint."""

    chats: list[str]


class DateListResponse(BaseModel):
    """Response for date list endpoint."""

    dates: list[str]
