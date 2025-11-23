from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class TripMemory(BaseModel):
    trip_id: str
    label: str
    created_at: datetime
    route_preview: str
    activities: List[str]
    packing_note: Optional[str] = None
    reminder_flag: Optional[str] = None


class Reminder(BaseModel):
    reminder_id: str
    message: str
    type: str = Field(default="gentle")
    related_trip_id: Optional[str] = None
    suggested_action: Optional[str] = None


class UserProfile(BaseModel):
    user_id: str
    email: str
    name: Optional[str] = None
    trips: List[TripMemory]
    reminders: List[Reminder]


class LoginRequest(BaseModel):
    email: str
    name: Optional[str] = None


class SaveTripRequest(BaseModel):
    user_id: str
    label: str
    route_preview: str
    activities: List[str]
    packing_note: Optional[str] = None
