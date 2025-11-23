from pydantic import BaseModel
from typing import List, Optional
from datetime import date
from enum import Enum

class ClimateBucket(str, Enum):
    VERY_COLD = "very_cold"  # < 0°C
    COLD = "cold"            # 0-10°C
    COOL = "cool"            # 10-18°C
    MILD = "mild"            # 18-25°C
    HOT = "hot"              # > 25°C

class TripDay(BaseModel):
    date: date
    city: str
    temp_min: float
    temp_max: float
    humidity: float
    rain_prob: float
    uv_index: float
    aqi: Optional[int] = None
    climate_bucket: ClimateBucket

class ClimateShock(BaseModel):
    from_city: str
    to_city: str
    temp_delta: float
    humidity_delta: float
    severity: str  # low, moderate, high

class ClothingItem(BaseModel):
    name: str
    temp_min: float
    temp_max: float
    tags: List[str]  # e.g., ["city", "rainproof", "ski"]
    weight_kg: float
    rental_possible: bool = False
    buyable_locally: bool = False
    bulkiness: int = 1  # 1-5 scale

class PackingCategory(str, Enum):
    MUST_PACK = "must_pack"
    OPTIONAL = "optional"
    RENT_OR_BUY = "rent_or_buy"

class PackingItem(BaseModel):
    item: ClothingItem
    category: PackingCategory
    rationale: str

class ComfortRisk(BaseModel):
    skin_dryness: float  # 0-1
    lip_dryness: float
    uv_risk: float
    throat_dryness: float

class ComfortKitItem(BaseModel):
    name: str
    reason: str

class FoodGuidance(BaseModel):
    city: str
    halal_availability: str  # low, medium, high
    veg_availability: str
    safe_cuisines: List[str]
    local_risks: List[str]
    search_terms: List[str]
    cultural_notes: str
    comparison_to_origin: str

class BrainwaveIdea(BaseModel):
    id: str
    title: str
    impact_area: str
    hook: str
    wow_factor: str
    actions: List[str]
    ai_leverage: str
