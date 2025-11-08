"""API endpoints for discussions."""

from typing import Any

from fastapi import APIRouter, HTTPException, Query

from backend.models import (
    ChatListResponse,
    DateListResponse,
    DiscussionDetail,
    DiscussionListResponse,
    DiscussionSummary,
    StatsResponse,
)
from backend.services.discussion_loader import DiscussionLoader

router = APIRouter(prefix="/api", tags=["discussions"])
loader = DiscussionLoader()


@router.get("/discussions", response_model=DiscussionListResponse)
async def get_discussions(
    chat: str | None = None,
    date_from: str | None = None,
    date_to: str | None = None,
    priority: list[str] = Query(default=[]),
    complexity_min: int | None = Query(default=None, ge=1, le=5),
    complexity_max: int | None = Query(default=None, ge=1, le=5),
    value_min: int | None = Query(default=None, ge=1, le=10),
    value_max: int | None = Query(default=None, ge=1, le=10),
    sentiment: list[str] = Query(default=[]),
    sort_by: str = "date",
    sort_order: str = "desc",
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=20, ge=1, le=100),
):
    """Get filtered and sorted list of discussions."""
    discussions = loader.load_all_discussions()

    # Apply filters
    if chat:
        discussions = [d for d in discussions if d["chat"] == chat]

    if date_from:
        discussions = [d for d in discussions if d["date"] >= date_from]

    if date_to:
        discussions = [d for d in discussions if d["date"] <= date_to]

    if priority:
        discussions = [d for d in discussions if d.get("priority") in priority]

    if complexity_min is not None:
        discussions = [d for d in discussions if d.get("complexity", 0) >= complexity_min]

    if complexity_max is not None:
        discussions = [d for d in discussions if d.get("complexity", 0) <= complexity_max]

    if value_min is not None:
        discussions = [
            d for d in discussions if d.get("practical_value", 0) >= value_min
        ]

    if value_max is not None:
        discussions = [
            d for d in discussions if d.get("practical_value", 0) <= value_max
        ]

    if sentiment:
        discussions = [d for d in discussions if d.get("sentiment") in sentiment]

    # Apply sorting
    reverse = sort_order == "desc"

    sort_key_map = {
        "date": lambda x: x["date"],
        "participants": lambda x: x.get("participant_count", 0),
        "messages": lambda x: x.get("message_count", 0),
        "value": lambda x: x.get("practical_value", 0),
        "complexity": lambda x: x.get("complexity", 0),
    }

    if sort_by in sort_key_map:
        discussions.sort(key=sort_key_map[sort_by], reverse=reverse)

    # Pagination
    total = len(discussions)
    start = (page - 1) * per_page
    end = start + per_page
    page_discussions = discussions[start:end]

    # Convert to summary model
    summaries = [
        DiscussionSummary(
            id=d["id"],
            topic=d["topic"],
            chat=d["chat"],
            date=d["date"],
            priority=d.get("priority", "medium"),
            complexity=d.get("complexity", 3),
            sentiment=d.get("sentiment", "neutral"),
            practical_value=d.get("practical_value", 5),
            participant_count=d.get("participant_count", 0),
            message_count=d.get("message_count", 0),
            keywords=d.get("keywords", []),
        )
        for d in page_discussions
    ]

    return DiscussionListResponse(
        total=total, page=page, per_page=per_page, discussions=summaries
    )


@router.get("/discussions/{discussion_id}", response_model=DiscussionDetail)
async def get_discussion_detail(discussion_id: str):
    """Get full discussion details."""
    discussion = loader.get_discussion_by_id(discussion_id)

    if not discussion:
        raise HTTPException(status_code=404, detail="Discussion not found")

    return DiscussionDetail(**discussion)


@router.get("/stats", response_model=StatsResponse)
async def get_stats():
    """Get overall statistics."""
    discussions = loader.load_all_discussions()

    if not discussions:
        return StatsResponse(
            total_discussions=0,
            total_chats=0,
            date_range={"from": "", "to": ""},
            by_priority={},
            by_complexity={},
            avg_participants=0,
            avg_messages=0,
            avg_practical_value=0,
        )

    # Calculate statistics
    chats = set(d["chat"] for d in discussions)
    dates = [d["date"] for d in discussions]

    by_priority: dict[str, int] = {}
    by_complexity: dict[str, int] = {}
    total_participants = 0
    total_messages = 0
    total_value = 0

    for d in discussions:
        priority = d.get("priority", "medium")
        by_priority[priority] = by_priority.get(priority, 0) + 1

        complexity = str(d.get("complexity", 3))
        by_complexity[complexity] = by_complexity.get(complexity, 0) + 1

        total_participants += d.get("participant_count", 0)
        total_messages += d.get("message_count", 0)
        total_value += d.get("practical_value", 0)

    count = len(discussions)

    return StatsResponse(
        total_discussions=count,
        total_chats=len(chats),
        date_range={"from": min(dates), "to": max(dates)},
        by_priority=by_priority,
        by_complexity=by_complexity,
        avg_participants=total_participants / count,
        avg_messages=total_messages / count,
        avg_practical_value=total_value / count,
    )


@router.get("/chats", response_model=ChatListResponse)
async def get_chats():
    """Get list of available chats."""
    chats = loader.get_chats()
    return ChatListResponse(chats=chats)


@router.get("/dates", response_model=DateListResponse)
async def get_dates(chat: str | None = None):
    """Get list of available dates."""
    dates = loader.get_dates(chat)
    return DateListResponse(dates=dates)
