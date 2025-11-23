from pydantic import BaseModel
from typing import List, Dict, Any
from models.internal import TripDay, ClimateShock, PackingItem, ComfortRisk, ComfortKitItem, FoodGuidance, BrainwaveIdea

class TripOverview(BaseModel):
    segments: List[Dict[str, Any]]
    climate_shocks: List[ClimateShock]

class PackingPlan(BaseModel):
    must_pack: List[PackingItem]
    optional: List[PackingItem]
    rent_or_buy: List[PackingItem]
    total_weight_kg: float
    summary: str

class PlaneOutfit(BaseModel):
    suggestions: List[str]

class ComfortAnalysis(BaseModel):
    risks: ComfortRisk
    kit_items: List[ComfortKitItem]
    summary: str

class TripAnalysisResponse(BaseModel):
    trip_overview: TripOverview
    daily_climate: List[TripDay]
    packing_plan: PackingPlan
    plane_outfit: PlaneOutfit
    comfort_analysis: ComfortAnalysis
    food_guidance: List[FoodGuidance]
    ai_brainwaves: List[BrainwaveIdea]
