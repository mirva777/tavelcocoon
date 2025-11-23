from typing import List
from models.input import Location, TripSegment, DietPreferences
from models.internal import FoodGuidance
from services.llm_service import LLMService

class FoodCultureEngine:
    def __init__(self, llm_service: LLMService):
        self.llm = llm_service

    async def generate_guidance(
        self,
        origin: Location,
        segments: List[TripSegment],
        diet: DietPreferences
    ) -> List[FoodGuidance]:
        """
        Generate food & culture guidance for each destination
        Uses LLM with structured output
        """
        guidance_list = []

        for seg in segments:
            prompt = self._build_food_prompt(origin, seg, diet)
            try:
                guidance_json = await self.llm.generate_structured(prompt=prompt)
                guidance = FoodGuidance(**guidance_json)
                guidance_list.append(guidance)
            except Exception as e:
                print(f"Error generating food guidance for {seg.city}: {e}")
                # Fallback to basic guidance
                guidance_list.append(self._get_fallback_guidance(seg.city))

        return guidance_list

    def _build_food_prompt(
        self,
        origin: Location,
        segment: TripSegment,
        diet: DietPreferences
    ) -> str:
        """Build LLM prompt for food guidance"""
        restrictions = self._format_restrictions(diet)

        return f"""
You are a travel food advisor specializing in dietary accommodations and cultural sensitivity.

**Traveler Profile:**
- Origin: {origin.city}
- Destination: {segment.city}
- Dietary pattern: {diet.pattern}
- Restrictions: {restrictions}
- Food openness: {diet.openness}

**Your Task:**
Analyze food availability and cultural dining norms for this traveler.

**Required Output Format (JSON only, no markdown):**
{{
  "city": "{segment.city}",
  "halal_availability": "low" | "medium" | "high",
  "veg_availability": "low" | "medium" | "high",
  "safe_cuisines": [
    "Cuisine name 1 that matches dietary needs",
    "Cuisine name 2"
  ],
  "local_risks": [
    "Specific risk 1 (e.g., 'Pork in most broths')",
    "Specific risk 2"
  ],
  "search_terms": [
    "Exact search query 1",
    "Exact search query 2"
  ],
  "cultural_notes": "1-2 sentences on dining etiquette, dress codes, tipping",
  "comparison_to_origin": "1-2 sentences comparing destination food to origin cuisine"
}}

Be practical and specific. Return ONLY the JSON object.
"""

    def _format_restrictions(self, diet: DietPreferences) -> str:
        restrictions = []
        if diet.needs_halal:
            restrictions.append("needs halal")
        if diet.avoids_pork:
            restrictions.append("no pork")
        if diet.avoids_beef:
            restrictions.append("no beef")
        if diet.lactose_intolerant:
            restrictions.append("lactose-free")
        if diet.gluten_sensitive:
            restrictions.append("gluten-free")
        return ", ".join(restrictions) if restrictions else "none"

    def _get_fallback_guidance(self, city: str) -> FoodGuidance:
        """Fallback guidance if LLM fails"""
        return FoodGuidance(
            city=city,
            halal_availability="medium",
            veg_availability="medium",
            safe_cuisines=["International restaurants", "Hotel dining"],
            local_risks=["Check ingredients if you have dietary restrictions"],
            search_terms=[f"halal restaurant {city}", f"vegetarian food {city}"],
            cultural_notes="Ask locals for recommendations and be clear about dietary needs.",
            comparison_to_origin="Food options vary, but major cities usually have diverse dining choices."
        )
