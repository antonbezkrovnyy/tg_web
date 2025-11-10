"""MongoDB database service for tg_web.

This service manages MongoDB connection and provides operations for:
- Users and auth (existing)
- Discussions data: import from analyzer JSON files, querying with filters, stats

All public methods include type hints and basic input validation.
"""

from typing import Optional, Any, Iterable
from datetime import datetime, timedelta
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo.errors import DuplicateKeyError
from pymongo import ASCENDING, DESCENDING
from pathlib import Path
import hashlib
import json
import os


class DatabaseService:
    """MongoDB database service."""
    
    def __init__(self):
        self.client: Optional[AsyncIOMotorClient] = None
        self.db: Optional[AsyncIOMotorDatabase] = None
        # Serialize imports (manual + periodic) to avoid overlapping file scans
        import asyncio
        self._import_lock = asyncio.Lock()
    
    async def connect(self):
        """Connect to MongoDB."""
        mongodb_url = os.getenv("MONGODB_URL", "mongodb://admin:password@localhost:27017/")
        mongodb_db = os.getenv("MONGODB_DB", "tg_web")
        
        self.client = AsyncIOMotorClient(mongodb_url)
        self.db = self.client[mongodb_db]
        
        # Test connection
        await self.db.command("ping")
        print(f"✓ Connected to MongoDB: {mongodb_db}")
    
    async def disconnect(self):
        """Disconnect from MongoDB."""
        if self.client:
            self.client.close()
            print("✓ Disconnected from MongoDB")

    # ========================================
    # DISCUSSIONS: INDEXES & UTILITIES
    # ========================================

    async def ensure_discussions_indexes(self) -> None:
        """Ensure required indexes for discussions collection exist.

        - Text index for search across topic, summary, keywords
        """
        assert self.db is not None, "Database is not connected"
        coll = self.db.discussions
        # Create text index if not exists; Mongo will de-duplicate by key spec
        await coll.create_index(
            [("topic", "text"), ("summary", "text"), ("keywords", "text")],
            name="discussions_text_index",
            default_language="russian",
        )

    @staticmethod
    def build_discussion_id(chat: str, date: str, ordinal_index: int) -> str:
        """Build stable discussion _id string.

        Args:
            chat: Chat name (e.g., "ru_python")
            date: Date string (YYYY-MM-DD)
            ordinal_index: Index of discussion in file (0..n-1)

        Returns:
            Stable string identifier used as Mongo _id.
        """
        if not chat or not date:
            raise ValueError("chat and date are required to build discussion id")
        if ordinal_index < 0:
            raise ValueError("ordinal_index must be >= 0")
        return f"{chat}|{date}|{ordinal_index}"

    # ========================================
    # DISCUSSIONS: IMPORT FROM FILES
    # ========================================

    async def import_discussions_from_path(self, data_path: Path) -> dict[str, int]:
        """Scan analyzer output directory and upsert discussions.

        Args:
            data_path: Root path with structure /{chat}/{date}.json

        Returns:
            Stats dict with counters: inserted, updated, skipped, errors, files_processed

        Raises:
            ValueError: If data_path does not exist
        """
        if not data_path.exists():
            raise ValueError(f"Data path does not exist: {data_path}")

        assert self.db is not None, "Database is not connected"
        coll = self.db.discussions

        stats = {"inserted": 0, "updated": 0, "skipped": 0, "errors": 0, "files_processed": 0}
        now = datetime.utcnow()

        # Ensure only one import runs at a time
        async with self._import_lock:
            # Iterate chats
            for chat_dir in data_path.iterdir():
                if not chat_dir.is_dir():
                    continue
                chat = chat_dir.name

                # Iterate dates
                for json_file in chat_dir.glob("*.json"):
                    stats["files_processed"] += 1
                    try:
                        with open(json_file, "r", encoding="utf-8") as f:
                            payload = json.load(f)
                    except Exception as e:  # JSON errors, IO errors
                        print(f"[import] Error reading {json_file}: {e}")
                        stats["errors"] += 1
                        continue

                    date = json_file.stem
                    discussions: list[dict[str, Any]] = payload.get("discussions", []) or []

                    for idx, d in enumerate(discussions):
                        try:
                            doc = self._normalize_discussion_doc(
                                chat=chat,
                                date=date,
                                ordinal_index=idx,
                                discussion=d,
                                source_file=f"{chat}/{date}.json",
                                imported_at=now,
                            )

                            # Upsert by _id
                            res = await coll.replace_one({"_id": doc["_id"]}, doc, upsert=True)
                            if res.matched_count == 0:
                                stats["inserted"] += 1
                            else:
                                if res.modified_count > 0:
                                    stats["updated"] += 1
                                else:
                                    stats["skipped"] += 1
                        except Exception as e:
                            print(f"[import] Error upserting discussion {chat}/{date}#{idx}: {e}")
                            stats["errors"] += 1

        return stats

    def _normalize_discussion_doc(
        self,
        *,
        chat: str,
        date: str,
        ordinal_index: int,
        discussion: dict[str, Any],
        source_file: str,
        imported_at: datetime,
    ) -> dict[str, Any]:
        """Normalize raw discussion dict into DB document shape.

        Missing optional fields are filled with sensible defaults.
        """
        _id = self.build_discussion_id(chat, date, ordinal_index)
        # Safely extract fields with defaults
        topic = discussion.get("topic", "")
        summary = discussion.get("summary", "")
        participants = discussion.get("participants", []) or []
        participant_count = int(discussion.get("participant_count", len(participants) or 0))
        message_count = int(discussion.get("message_count", 0))
        priority = discussion.get("priority", "medium")
        complexity = int(discussion.get("complexity", 3))
        sentiment = discussion.get("sentiment", "neutral")
        practical_value = int(discussion.get("practical_value", 5))
        keywords = discussion.get("keywords", []) or []
        expert_comment = discussion.get("expert_comment", {}) or {}
        message_links = discussion.get("message_links", []) or []

        return {
            "_id": _id,
            "chat": chat,
            "date": date,
            "ordinal_index": ordinal_index,
            "topic": topic,
            "summary": summary,
            "participants": participants,
            "participant_count": participant_count,
            "message_count": message_count,
            "priority": priority,
            "complexity": complexity,
            "sentiment": sentiment,
            "practical_value": practical_value,
            "keywords": keywords,
            "expert_comment": {
                "problem_analysis": expert_comment.get("problem_analysis", ""),
                "common_mistakes": expert_comment.get("common_mistakes", []) or [],
                "best_practices": expert_comment.get("best_practices", []) or [],
                "actionable_insights": expert_comment.get("actionable_insights", []) or [],
                "learning_resources": expert_comment.get("learning_resources", []) or [],
            },
            "message_links": message_links,
            "imported_at": imported_at,
            "source_file": source_file,
            "batch_id": discussion.get("batch_id"),
        }

    # ========================================
    # DISCUSSIONS: QUERIES
    # ========================================

    async def get_discussion_by_id(self, discussion_id: str) -> Optional[dict]:
        """Get single discussion by its _id."""
        assert self.db is not None
        return await self.db.discussions.find_one({"_id": discussion_id})

    def _build_discussions_filter(
        self,
        *,
        chat: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        priority: Optional[list[str]] = None,
        complexity_min: Optional[int] = None,
        complexity_max: Optional[int] = None,
        value_min: Optional[int] = None,
        value_max: Optional[int] = None,
        sentiment: Optional[list[str]] = None,
        q: Optional[str] = None,
    ) -> dict[str, Any]:
        """Build MongoDB filter dict for discussions list queries."""
        flt: dict[str, Any] = {}
        if chat:
            flt["chat"] = chat
        if date_from or date_to:
            flt["date"] = {}
            if date_from:
                flt["date"]["$gte"] = date_from
            if date_to:
                flt["date"]["$lte"] = date_to
            if not flt["date"]:
                del flt["date"]
        if priority:
            flt["priority"] = {"$in": priority}
        if complexity_min is not None or complexity_max is not None:
            rng: dict[str, Any] = {}
            if complexity_min is not None:
                rng["$gte"] = complexity_min
            if complexity_max is not None:
                rng["$lte"] = complexity_max
            flt["complexity"] = rng
        if value_min is not None or value_max is not None:
            rng: dict[str, Any] = {}
            if value_min is not None:
                rng["$gte"] = value_min
            if value_max is not None:
                rng["$lte"] = value_max
            flt["practical_value"] = rng
        if sentiment:
            flt["sentiment"] = {"$in": sentiment}
        if q:
            flt["$text"] = {"$search": q}
        return flt

    async def list_discussions(
        self,
        *,
        chat: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        priority: Optional[list[str]] = None,
        complexity_min: Optional[int] = None,
        complexity_max: Optional[int] = None,
        value_min: Optional[int] = None,
        value_max: Optional[int] = None,
        sentiment: Optional[list[str]] = None,
        q: Optional[str] = None,
        sort_by: str = "date",
        sort_order: str = "desc",
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[int, list[dict]]:
        """Query discussions with filters, sorting and pagination.

        Returns total count and list of documents.
        """
        assert self.db is not None
        flt = self._build_discussions_filter(
            chat=chat,
            date_from=date_from,
            date_to=date_to,
            priority=priority,
            complexity_min=complexity_min,
            complexity_max=complexity_max,
            value_min=value_min,
            value_max=value_max,
            sentiment=sentiment,
            q=q,
        )

        sort_map = {
            "date": ("date", DESCENDING if sort_order == "desc" else ASCENDING),
            "participants": ("participant_count", DESCENDING if sort_order == "desc" else ASCENDING),
            "messages": ("message_count", DESCENDING if sort_order == "desc" else ASCENDING),
            "value": ("practical_value", DESCENDING if sort_order == "desc" else ASCENDING),
            "complexity": ("complexity", DESCENDING if sort_order == "desc" else ASCENDING),
        }
        sort_spec = sort_map.get(sort_by, sort_map["date"])

        coll = self.db.discussions
        total = await coll.count_documents(flt)

        cursor = (
            coll.find(flt, projection={})
            .sort([sort_spec])
            .skip(max(0, skip))
            .limit(max(0, limit))
        )
        items = [doc async for doc in cursor]
        return total, items

    async def get_stats(self) -> dict[str, Any]:
        """Compute aggregate statistics for discussions collection."""
        assert self.db is not None
        coll = self.db.discussions
        pipeline = [
            {
                "$facet": {
                    "basic": [
                        {"$count": "total_discussions"},
                    ],
                    "chats": [
                        {"$group": {"_id": "$chat"}},
                        {"$count": "total_chats"},
                    ],
                    "dates": [
                        {"$group": {"_id": None, "min": {"$min": "$date"}, "max": {"$max": "$date"}}},
                    ],
                    "by_priority": [
                        {"$group": {"_id": "$priority", "count": {"$sum": 1}}},
                    ],
                    "by_complexity": [
                        {"$group": {"_id": "$complexity", "count": {"$sum": 1}}},
                    ],
                    "averages": [
                        {
                            "$group": {
                                "_id": None,
                                "avg_participants": {"$avg": "$participant_count"},
                                "avg_messages": {"$avg": "$message_count"},
                                "avg_practical_value": {"$avg": "$practical_value"},
                            }
                        }
                    ],
                }
            }
        ]
        agg = await coll.aggregate(pipeline).to_list(1)
        if not agg:
            return {
                "total_discussions": 0,
                "total_chats": 0,
                "date_range": {"from": "", "to": ""},
                "by_priority": {},
                "by_complexity": {},
                "avg_participants": 0,
                "avg_messages": 0,
                "avg_practical_value": 0,
            }
        row = agg[0]

        def get_first_or_default(arr: list[dict], key: str, default: Any) -> Any:
            return (arr[0].get(key) if arr else default)

        by_priority = {str(it["_id"]): int(it["count"]) for it in row.get("by_priority", [])}
        by_complexity = {str(it["_id"]): int(it["count"]) for it in row.get("by_complexity", [])}
        dates = get_first_or_default(row.get("dates", []), None, None)
        date_range = {"from": dates.get("min", ""), "to": dates.get("max", "")} if dates else {"from": "", "to": ""}
        averages = get_first_or_default(row.get("averages", []), None, None) or {}

        return {
            "total_discussions": int(get_first_or_default(row.get("basic", []), "total_discussions", 0) or 0),
            "total_chats": int(get_first_or_default(row.get("chats", []), "total_chats", 0) or 0),
            "date_range": date_range,
            "by_priority": by_priority,
            "by_complexity": by_complexity,
            "avg_participants": float(averages.get("avg_participants", 0) or 0),
            "avg_messages": float(averages.get("avg_messages", 0) or 0),
            "avg_practical_value": float(averages.get("avg_practical_value", 0) or 0),
        }

    async def get_chats(self) -> list[str]:
        """Return distinct chat names from discussions."""
        assert self.db is not None
        vals = await self.db.discussions.distinct("chat")
        return sorted([v for v in vals if isinstance(v, str)])

    async def get_dates(self, chat: Optional[str] = None) -> list[str]:
        """Return distinct dates (optionally filtered by chat)."""
        assert self.db is not None
        flt: dict[str, Any] = {"chat": chat} if chat else {}
        vals = await self.db.discussions.distinct("date", filter=flt)
        return sorted([v for v in vals if isinstance(v, str)])
    
    # ========================================
    # USER OPERATIONS
    # ========================================
    
    async def get_user_by_username(self, username: str) -> Optional[dict]:
        """Get user by username."""
        return await self.db.users.find_one({"username": username})
    
    async def get_user_by_id(self, user_id: str) -> Optional[dict]:
        """Get user by ID."""
        from bson import ObjectId
        return await self.db.users.find_one({"_id": ObjectId(user_id)})
    
    async def create_user(self, user_data: dict) -> str:
        """Create new user. Returns user_id."""
        from bson import Int64
        
        # Don't overwrite if already provided (for admin user)
        if "created_at" not in user_data:
            user_data["created_at"] = datetime.utcnow()
        if "last_login" not in user_data:
            user_data["last_login"] = datetime.utcnow()
        
        # Set defaults
        if "role" not in user_data:
            user_data["role"] = "user"
        if "subscription_plan" not in user_data:
            user_data["subscription_plan"] = "free"
        if "subscription_status" not in user_data:
            user_data["subscription_status"] = "active"
        if "daily_requests_count" not in user_data:
            user_data["daily_requests_count"] = 0
        if "total_requests" not in user_data:
            user_data["total_requests"] = Int64(0)  # Use Int64 for long type
        else:
            # Ensure total_requests is Int64
            user_data["total_requests"] = Int64(user_data["total_requests"])
        if "is_blocked" not in user_data:
            user_data["is_blocked"] = False
        
        # Set daily reset time (tomorrow at 00:00 UTC)
        if "daily_requests_reset_at" not in user_data:
            tomorrow = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
            user_data["daily_requests_reset_at"] = tomorrow
        
        try:
            result = await self.db.users.insert_one(user_data)
            return str(result.inserted_id)
        except DuplicateKeyError:
            raise ValueError("User with this username already exists")
    
    async def update_user_last_login(self, user_id: str):
        """Update user's last login timestamp."""
        from bson import ObjectId
        await self.db.users.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"last_login": datetime.utcnow()}}
        )
    
    async def increment_user_requests(self, user_id: str):
        """Increment user's request counters."""
        from bson import ObjectId
        now = datetime.utcnow()
        
        # Get user to check if daily counter needs reset
        user = await self.get_user_by_id(user_id)
        if not user:
            return
        
        # Check if we need to reset daily counter
        if user.get("daily_requests_reset_at", now) <= now:
            # Reset daily counter
            tomorrow = now.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
            await self.db.users.update_one(
                {"_id": ObjectId(user_id)},
                {
                    "$set": {
                        "daily_requests_count": 1,
                        "daily_requests_reset_at": tomorrow
                    },
                    "$inc": {"total_requests": 1}
                }
            )
        else:
            # Just increment
            await self.db.users.update_one(
                {"_id": ObjectId(user_id)},
                {
                    "$inc": {
                        "daily_requests_count": 1,
                        "total_requests": 1
                    }
                }
            )
    
    # ========================================
    # REFRESH TOKEN OPERATIONS
    # ========================================
    
    async def save_refresh_token(self, user_id: str, token_hash: str, expires_at: datetime, ip_address: str = None, user_agent: str = None):
        """Save refresh token to database."""
        from bson import ObjectId
        token_data = {
            "user_id": ObjectId(user_id),
            "token_hash": token_hash,
            "expires_at": expires_at,
            "created_at": datetime.utcnow(),
            "last_used_at": datetime.utcnow(),
            "ip_address": ip_address,
            "user_agent": user_agent
        }
        await self.db.refresh_tokens.insert_one(token_data)
    
    async def get_refresh_token(self, token_hash: str) -> Optional[dict]:
        """Get refresh token by hash."""
        return await self.db.refresh_tokens.find_one({"token_hash": token_hash})
    
    async def delete_refresh_token(self, token_hash: str):
        """Delete refresh token (logout)."""
        await self.db.refresh_tokens.delete_one({"token_hash": token_hash})
    
    async def update_refresh_token_used(self, token_hash: str):
        """Update refresh token last_used_at."""
        await self.db.refresh_tokens.update_one(
            {"token_hash": token_hash},
            {"$set": {"last_used_at": datetime.utcnow()}}
        )
    
    # ========================================
    # USAGE LOGS
    # ========================================
    
    async def log_request(self, user_id: str, endpoint: str, method: str, status_code: int, response_time_ms: int = None, ip_address: str = None, user_agent: str = None):
        """Log API request."""
        from bson import ObjectId
        log_data = {
            "user_id": ObjectId(user_id),
            "endpoint": endpoint,
            "method": method,
            "status_code": status_code,
            "response_time_ms": response_time_ms,
            "timestamp": datetime.utcnow(),
            "ip_address": ip_address,
            "user_agent": user_agent
        }
        await self.db.usage_logs.insert_one(log_data)


# Global database instance
db_service = DatabaseService()


async def get_database() -> DatabaseService:
    """Dependency to get database service."""
    return db_service
