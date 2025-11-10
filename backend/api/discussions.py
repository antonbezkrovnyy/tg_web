"""API endpoints for discussions (Mongo-backed)."""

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
from backend.services.database import db_service
from backend.config import DATA_PATH

router = APIRouter(prefix="/api", tags=["discussions"])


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
    q: str | None = Query(default=None, description="Text search query"),
    sort_by: str = "date",
    sort_order: str = "desc",
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=20, ge=1, le=100),
):
    """Get filtered and sorted list of discussions (MongoDB)."""
    skip = (page - 1) * per_page
    total, items = await db_service.list_discussions(
        chat=chat,
        date_from=date_from,
        date_to=date_to,
        priority=priority or None,
        complexity_min=complexity_min,
        complexity_max=complexity_max,
        value_min=value_min,
        value_max=value_max,
        sentiment=sentiment or None,
        q=q,
        sort_by=sort_by,
        sort_order=sort_order,
        skip=skip,
        limit=per_page,
    )

    summaries = [
        DiscussionSummary(
            id=d.get("_id"),
            topic=d.get("topic", ""),
            chat=d.get("chat", ""),
            date=d.get("date", ""),
            priority=d.get("priority", "medium"),
            complexity=d.get("complexity", 3),
            sentiment=d.get("sentiment", "neutral"),
            practical_value=d.get("practical_value", 5),
            participant_count=d.get("participant_count", 0),
            message_count=d.get("message_count", 0),
            keywords=d.get("keywords", []),
        )
        for d in items
    ]

    return DiscussionListResponse(total=total, page=page, per_page=per_page, discussions=summaries)


@router.get("/discussions/{discussion_id}", response_model=DiscussionDetail)
async def get_discussion_detail(discussion_id: str):
    """Get full discussion details."""
    discussion = await db_service.get_discussion_by_id(discussion_id)

    if not discussion:
        raise HTTPException(status_code=404, detail="Discussion not found")

    mapped = {
        "id": discussion.get("_id"),
        "topic": discussion.get("topic", ""),
        "chat": discussion.get("chat", ""),
        "date": discussion.get("date", ""),
        "priority": discussion.get("priority", "medium"),
        "complexity": discussion.get("complexity", 3),
        "sentiment": discussion.get("sentiment", "neutral"),
        "practical_value": discussion.get("practical_value", 5),
        "participant_count": discussion.get("participant_count", 0),
        "message_count": discussion.get("message_count", 0),
        "keywords": discussion.get("keywords", []),
        "summary": discussion.get("summary", ""),
        "participants": discussion.get("participants", []),
        "expert_comment": discussion.get(
            "expert_comment",
            {
                "problem_analysis": "",
                "common_mistakes": [],
                "best_practices": [],
                "actionable_insights": [],
                "learning_resources": [],
            },
        ),
        "message_links": discussion.get("message_links", []),
    }
    return DiscussionDetail(**mapped)


@router.get("/stats", response_model=StatsResponse)
async def get_stats():
    """Get overall statistics."""
    stats = await db_service.get_stats()
    return StatsResponse(**stats)


@router.get("/chats", response_model=ChatListResponse)
async def get_chats():
    """Get list of available chats."""
    chats = await db_service.get_chats()
    return ChatListResponse(chats=chats)


@router.get("/dates", response_model=DateListResponse)
async def get_dates(chat: str | None = None):
    """Get list of available dates."""
    dates = await db_service.get_dates(chat)
    return DateListResponse(dates=dates)


@router.post("/import")
async def trigger_import():
    """Manually trigger re-import from DATA_PATH. Returns import stats."""
    try:
        stats = await db_service.import_discussions_from_path(DATA_PATH)
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Import failed: {e}")
