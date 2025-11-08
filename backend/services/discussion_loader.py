"""Service for loading and filtering discussions from JSON files."""

import json
from pathlib import Path
from typing import Any

from backend.config import DATA_PATH


class DiscussionLoader:
    """Loads discussions from analyzer output JSON files."""

    def __init__(self, data_path: Path = DATA_PATH):
        """Initialize loader with data path."""
        self.data_path = data_path

    def load_all_discussions(self) -> list[dict[str, Any]]:
        """Load all discussions from all chats and dates."""
        discussions = []

        if not self.data_path.exists():
            return discussions

        # Iterate through all chat directories
        for chat_dir in self.data_path.iterdir():
            if not chat_dir.is_dir():
                continue

            chat_name = chat_dir.name

            # Iterate through all JSON files in chat directory
            for json_file in chat_dir.glob("*.json"):
                try:
                    with open(json_file, "r", encoding="utf-8") as f:
                        data = json.load(f)

                    date = json_file.stem  # filename without extension

                    # Add each discussion with metadata
                    for idx, disc in enumerate(data.get("discussions", [])):
                        disc_with_meta = {
                            "id": f"{chat_name}_{date}_{idx}",
                            "chat": chat_name,
                            "date": date,
                            **disc,
                        }
                        discussions.append(disc_with_meta)

                except (json.JSONDecodeError, KeyError) as e:
                    print(f"Error loading {json_file}: {e}")
                    continue

        return discussions

    def get_discussion_by_id(self, discussion_id: str) -> dict[str, Any] | None:
        """Get single discussion by ID."""
        # Parse ID: chat_date_index
        parts = discussion_id.split("_")
        if len(parts) < 3:
            return None

        # Reconstruct chat name (may contain underscores)
        index = int(parts[-1])
        date = parts[-2]
        chat = "_".join(parts[:-2])

        json_file = self.data_path / chat / f"{date}.json"

        if not json_file.exists():
            return None

        try:
            with open(json_file, "r", encoding="utf-8") as f:
                data = json.load(f)

            discussions = data.get("discussions", [])
            if index >= len(discussions):
                return None

            disc = discussions[index]
            return {
                "id": discussion_id,
                "chat": chat,
                "date": date,
                **disc,
            }

        except (json.JSONDecodeError, KeyError, IndexError):
            return None

    def get_chats(self) -> list[str]:
        """Get list of available chats."""
        if not self.data_path.exists():
            return []

        return [d.name for d in self.data_path.iterdir() if d.is_dir()]

    def get_dates(self, chat: str | None = None) -> list[str]:
        """Get list of available dates (optionally filtered by chat)."""
        dates = set()

        if not self.data_path.exists():
            return []

        if chat:
            # Get dates for specific chat
            chat_dir = self.data_path / chat
            if chat_dir.exists():
                dates.update(f.stem for f in chat_dir.glob("*.json"))
        else:
            # Get dates from all chats
            for chat_dir in self.data_path.iterdir():
                if chat_dir.is_dir():
                    dates.update(f.stem for f in chat_dir.glob("*.json"))

        return sorted(list(dates))
