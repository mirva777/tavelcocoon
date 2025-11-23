from pydantic import BaseModel
from typing import List, Optional
from datetime import date

class Location(BaseModel):
    city: str
    lat: Optional[float] = None
    lon: Optional[float] = None

class TripSegment(BaseModel):
    city: str
    lat: Optional[float] = None
    lon: Optional[float] = None
    arrival_date: date
    departure_date: date

class DietPreferences(BaseModel):
    pattern: str  # omnivore, vegetarian, vegan, pescatarian
    needs_halal: bool = False
    avoids_pork: bool = False
    avoids_beef: bool = False
    lactose_intolerant: bool = False
    gluten_sensitive: bool = False
    openness: str = "medium"  # low, medium, high

class TripAnalysisRequest(BaseModel):
    origin: Location
    segments: List[TripSegment]
    luggage_limit_kg: float
    activities: List[str]
    diet: DietPreferences
    selfie_base64: Optional[str] = None
