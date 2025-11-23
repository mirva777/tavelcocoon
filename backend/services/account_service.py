import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, List

from models.account import Reminder, TripMemory, UserProfile


class AccountService:
    """Very lightweight JSON backed account + trip memory store."""

    def __init__(self, storage_path: Path | None = None):
        base_path = Path(storage_path) if storage_path else Path(__file__).resolve().parent.parent / "data"
        base_path.mkdir(parents=True, exist_ok=True)
        self._storage_file = base_path / "account_storage.json"
        if not self._storage_file.exists():
            self._storage_file.write_text(json.dumps({"users": {}}, indent=2))

    def login(self, email: str, name: str | None = None) -> UserProfile:
        data = self._load()
        users: Dict[str, Dict] = data["users"]
        existing = next((user for user in users.values() if user["email"].lower() == email.lower()), None)

        if existing:
            profile_dict = existing
        else:
            user_id = uuid.uuid4().hex
            profile_dict = {
                "user_id": user_id,
                "email": email,
                "name": name,
                "trips": [],
            }
            users[user_id] = profile_dict
            self._save(data)

        reminders = self._generate_reminders(profile_dict.get("trips", []))
        return UserProfile(
            user_id=profile_dict["user_id"],
            email=profile_dict["email"],
            name=profile_dict.get("name"),
            trips=[TripMemory(**trip) for trip in profile_dict.get("trips", [])],
            reminders=reminders,
        )

    def save_trip(
        self,
        user_id: str,
        label: str,
        route_preview: str,
        activities: List[str],
        packing_note: str | None,
    ) -> TripMemory:
        data = self._load()
        users: Dict[str, Dict] = data["users"]
        if user_id not in users:
            raise ValueError("User does not exist")

        trip_entry = {
            "trip_id": uuid.uuid4().hex,
            "label": label,
            "created_at": datetime.utcnow().isoformat(),
            "route_preview": route_preview,
            "activities": activities,
            "packing_note": packing_note,
            "reminder_flag": "climate_shock" if "shock" in (packing_note or "").lower() else None,
        }

        user_entry = users[user_id]
        trips: List[Dict] = user_entry.setdefault("trips", [])
        trips.insert(0, trip_entry)
        user_entry["trips"] = trips[:5]  # keep short history
        self._save(data)
        return TripMemory(**trip_entry)

    def dashboard(self, user_id: str) -> UserProfile:
        data = self._load()
        users: Dict[str, Dict] = data["users"]
        if user_id not in users:
            raise ValueError("User does not exist")

        user_entry = users[user_id]
        trips = [TripMemory(**trip) for trip in user_entry.get("trips", [])]
        reminders = self._generate_reminders(user_entry.get("trips", []))
        return UserProfile(
            user_id=user_entry["user_id"],
            email=user_entry["email"],
            name=user_entry.get("name"),
            trips=trips,
            reminders=reminders,
        )

    def _generate_reminders(self, trips: List[Dict]) -> List[Reminder]:
        reminders: List[Reminder] = []
        for trip in trips[:3]:
            activities = trip.get("activities", [])
            if any(act in ("skiing", "snow", "mountain") for act in activities):
                reminders.append(
                    Reminder(
                        reminder_id=uuid.uuid4().hex,
                        type="gear",
                        related_trip_id=trip["trip_id"],
                        message=f"Wax skis + pack thermal socks before repeating {trip['label']}",
                        suggested_action="Review cold-weather kit",
                    )
                )
            if "business" in activities:
                reminders.append(
                    Reminder(
                        reminder_id=uuid.uuid4().hex,
                        type="style",
                        related_trip_id=trip["trip_id"],
                        message=f"Sync pressed outfits / chargers before {trip['label']}",
                        suggested_action="Schedule wardrobe check",
                    )
                )
        if not reminders and trips:
            last_trip = trips[0]
            reminders.append(
                Reminder(
                    reminder_id=uuid.uuid4().hex,
                    related_trip_id=last_trip["trip_id"],
                    message=f"Re-use best performing packing list from {last_trip['label']}",
                    suggested_action="Clone packing plan",
                )
            )
        return reminders

    def _load(self) -> Dict:
        return json.loads(self._storage_file.read_text())

    def _save(self, data: Dict) -> None:
        self._storage_file.write_text(json.dumps(data, indent=2))
