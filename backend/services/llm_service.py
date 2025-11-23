import httpx
from typing import List, Dict, Any
from models.internal import PackingItem, TripDay, ComfortRisk, ComfortKitItem
import json
import os

class LLMService:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY", "DEMO_KEY")
        self.base_url = "https://generativelanguage.googleapis.com/v1beta"

    async def generate_structured(self, prompt: str, schema: Dict = None) -> Dict:
        """Generate structured JSON response from LLM"""
        # For hackathon demo without API key: return mock data
        if self.api_key == "DEMO_KEY":
            return self._get_mock_structured_response(prompt)

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.base_url}/models/gemini-pro:generateContent?key={self.api_key}",
                    headers={
                        "Content-Type": "application/json"
                    },
                    json={
                        "contents": [{
                            "parts": [{
                                "text": prompt + "\n\nReturn ONLY valid JSON, no other text."
                            }]
                        }],
                        "generationConfig": {
                            "temperature": 0.7,
                            "maxOutputTokens": 1024
                        }
                    },
                    timeout=30.0
                )

                result = response.json()
                text = result["candidates"][0]["content"]["parts"][0]["text"]

                # Clean up markdown code blocks if present
                text = text.strip()
                if text.startswith("```json"):
                    text = text[7:]
                if text.startswith("```"):
                    text = text[3:]
                if text.endswith("```"):
                    text = text[:-3]
                text = text.strip()

                # Parse JSON
                return json.loads(text)

            except Exception as e:
                print(f"Gemini API error: {e}")
                return self._get_mock_structured_response(prompt)

    async def generate_text(self, prompt: str, max_tokens: int = 256) -> str:
        """Generate text response from LLM"""
        # For hackathon demo without API key: return mock text
        if self.api_key == "DEMO_KEY":
            return self._get_mock_text_response(prompt)

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.base_url}/models/gemini-pro:generateContent?key={self.api_key}",
                    headers={
                        "Content-Type": "application/json"
                    },
                    json={
                        "contents": [{
                            "parts": [{
                                "text": prompt
                            }]
                        }],
                        "generationConfig": {
                            "temperature": 0.7,
                            "maxOutputTokens": max_tokens
                        }
                    },
                    timeout=30.0
                )

                result = response.json()
                return result["candidates"][0]["content"]["parts"][0]["text"].strip()

            except Exception as e:
                print(f"Gemini API error: {e}")
                return self._get_mock_text_response(prompt)

    async def validate_packing_items(
        self,
        must_pack: List[PackingItem],
        optional: List[PackingItem],
        daily_climate: List[TripDay],
        activities: List[str]
    ) -> tuple[List[PackingItem], List[PackingItem]]:
        """Use Gemini to validate packing items and filter inappropriate suggestions"""

        # Build climate summary
        temp_ranges = [f"{day.city}: {int(day.temp_min)}-{int(day.temp_max)}°C" for day in daily_climate[:5]]
        climate_summary = ", ".join(temp_ranges)

        # Build item lists
        must_pack_items = [{"name": item.item.name, "tags": list(item.item.tags), "temp_range": f"{item.item.temp_min}-{item.item.temp_max}°C"} for item in must_pack]
        optional_items = [{"name": item.item.name, "tags": list(item.item.tags), "temp_range": f"{item.item.temp_min}-{item.item.temp_max}°C"} for item in optional]

        prompt = f"""
You are a smart packing advisor. Review this packing list and remove any inappropriate items.

Trip Climate: {climate_summary}
Activities: {', '.join(activities)}

Must Pack Items:
{json.dumps(must_pack_items, indent=2)}

Optional Items:
{json.dumps(optional_items, indent=2)}

Rules:
1. Remove items that don't match the climate (e.g., swimsuit for freezing temps, heavy coat for hot weather)
2. Remove items that don't match activities (e.g., ski gear when not skiing)
3. Keep versatile items that could be useful
4. Keep essential items like underwear, socks

Return JSON with two arrays:
{{
  "validated_must_pack": ["item name 1", "item name 2", ...],
  "validated_optional": ["item name 1", ...]
}}
"""

        result = await self.generate_structured(prompt)

        print(f"DEBUG - Validation result: {result}")
        print(f"DEBUG - Original must_pack: {len(must_pack)}, optional: {len(optional)}")

        # Filter items based on Gemini's validation
        validated_must_pack = [
            item for item in must_pack
            if item.item.name in result.get("validated_must_pack", [item.item.name for item in must_pack])
        ]

        validated_optional = [
            item for item in optional
            if item.item.name in result.get("validated_optional", [item.item.name for item in optional])
        ]

        print(f"DEBUG - After validation must_pack: {len(validated_must_pack)}, optional: {len(validated_optional)}")
        print(f"DEBUG - Validated must items: {[item.item.name for item in validated_must_pack]}")
        print(f"DEBUG - Validated optional items: {[item.item.name for item in validated_optional]}")

        return validated_must_pack, validated_optional

    async def generate_packing_summary(
        self,
        must_pack: List[PackingItem],
        optional: List[PackingItem],
        rent_or_buy: List[PackingItem],
        daily_climate: List[TripDay],
        activities: List[str]
    ) -> str:
        """Generate AI-powered activity-specific packing summary"""

        # Get temperature range
        temps = [f"{day.city}: {int(day.temp_min)}-{int(day.temp_max)}°C" for day in daily_climate[:3]]
        climate_summary = ", ".join(temps)

        prompt = f"""
Write a personalized 2-3 sentence packing summary for this trip:

Climate: {climate_summary}
Activities: {', '.join(activities)}
Must pack: {len(must_pack)} items
Optional: {len(optional)} items
Rent/buy locally: {len(rent_or_buy)} items

Focus on how the packing list is optimized for their specific activities and climate. Be encouraging and specific.
"""
        return await self.generate_text(prompt, max_tokens=256)

    async def generate_plane_outfit(self, departure_day: TripDay, arrival_day: TripDay) -> List[str]:
        """Generate smart plane outfit suggestions based on climate change"""
        
        # Calculate temperature delta
        temp_delta = arrival_day.temp_max - departure_day.temp_max
        
        suggestions = []
        
        # Strategy based on temperature difference
        if abs(temp_delta) > 15:
            # Big climate change
            if temp_delta > 0:
                # Going from cold to hot
                suggestions.append(f"Wear warm layers for departure ({int(departure_day.temp_max)}°C) - you'll shed them during travel to {int(arrival_day.temp_max)}°C")
                suggestions.append("Layer strategically: base layer + sweater + removable jacket")
                suggestions.append("Wear your heaviest shoes/boots on the plane to save luggage space")
                suggestions.append("Keep a t-shirt in your carry-on to change into before landing")
            else:
                # Going from hot to cold  
                suggestions.append(f"Dress light for departure ({int(departure_day.temp_max)}°C), pack warm layers in carry-on for {int(arrival_day.temp_max)}°C arrival")
                suggestions.append("Bring a packable down jacket or heavy sweater easily accessible")
                suggestions.append("Wear comfortable shoes but pack warm socks in your personal item")
                suggestions.append("Change into warm layers 30 min before landing")
        elif abs(temp_delta) > 8:
            # Moderate climate change
            suggestions.append(f"Temperatures shift from {int(departure_day.temp_max)}°C to {int(arrival_day.temp_max)}°C - dress in adaptable layers")
            suggestions.append("Wear a versatile base with a light jacket you can easily remove or add")
            suggestions.append("Bring a scarf or cardigan for flexibility")
            suggestions.append("Slip-on shoes make security easier")
        else:
            # Similar climates
            suggestions.append(f"Similar temperatures ({int(departure_day.temp_max)}°C to {int(arrival_day.temp_max)}°C) - dress comfortably for the plane")
            suggestions.append("Wear your most versatile outfit that works in both places")
            suggestions.append("Comfortable layers + slip-on shoes for easy security")
            suggestions.append("Save heavy items like jeans or jackets for your luggage if possible")
        
        return suggestions[:4]  # Return max 4 suggestions

    async def generate_comfort_summary(self, risks: ComfortRisk, kit_items: List[ComfortKitItem]) -> str:
        """Generate comfort analysis summary"""
        prompt = f"""
Write a 1-2 sentence comfort summary:
- Skin dryness risk: {risks.skin_dryness:.0%}
- UV risk: {risks.uv_risk:.0%}
- Kit items: {[item.name for item in kit_items[:3]]}

Be reassuring and helpful.
"""
        return await self.generate_text(prompt, max_tokens=128)

    async def generate_brainwaves(
        self,
        origin_city: str,
        segments: List[Dict[str, Any]],
        activities: List[str],
        daily_climate: List[TripDay],
        packing_summary: str,
        comfort_summary: str
    ) -> List[Dict[str, Any]]:
        """Create wow-effect Gemini ideas that remix all analyses"""

        if not daily_climate:
            climate_notes = "No climate data available"
        else:
            climate_notes = ", ".join(
                [
                    f"{day.city} {day.date.strftime('%b %d')}: {int(day.temp_min)}-{int(day.temp_max)}°C, humidity {int(day.humidity)}%"
                    for day in daily_climate[:5]
                ]
            )

        if segments:
            dest_timeline = ", ".join(
                [
                    f"{seg.get('city', 'Stop')} ({seg.get('arrival', '?')} → {seg.get('departure', '?')})"
                    for seg in segments
                    if seg.get('arrival') and seg.get('departure')
                ]
            )
        else:
            dest_timeline = "Single city itinerary"

        activity_line = ", ".join(activities) if activities else "no declared activities"

        prompt = f"""
You are the speculative design lab inside the Body Comfort Travel Planner.
Given:
- Origin: {origin_city or 'Unknown'}
- Destinations: {dest_timeline}
- Activities: {activity_line}
- Climate snapshots: {climate_notes}
- Packing focus: {packing_summary}
- Comfort focus: {comfort_summary}

Invent 3 futuristic but actionable "travel brainwaves" that show off how Gemini is co-planning the trip.
Each brainwave should feel like a micro-product demo with a crisp wow factor line.
Return strict JSON:
{{
  "brainwaves": [
    {{
      "id": "slug-case-id",
      "title": "4-6 word title",
      "impact_area": "one of: packing, comfort, arrival, food, recovery",
      "hook": "1 sentence describing what the traveler experiences",
      "wow_factor": "<= 8 words highlighting why it's magical",
      "actions": ["3 compact imperative steps"],
      "ai_leverage": "How Gemini/AI is being used"
    }}
  ]
}}
"""

        result = await self.generate_structured(prompt)
        brainwaves = result.get("brainwaves") if isinstance(result, dict) else None
        if isinstance(brainwaves, list):
            return brainwaves[:3]
        return []

    def _get_mock_packing_validation(self, prompt: str) -> Dict:
        """Validate packing items based on climate and activities"""
        import json

        # Extract climate info
        climate_line = [line for line in prompt.split('\n') if 'Trip Climate:' in line]
        climate_summary = climate_line[0].split('Trip Climate:')[1].strip() if climate_line else ""

        # Extract activities
        activities_line = [line for line in prompt.split('\n') if 'Activities:' in line]
        activities_str = activities_line[0].split('Activities:')[1].strip() if activities_line else ""
        activities = [a.strip().lower() for a in activities_str.split(',')]

        # Parse temperatures from climate summary
        temps = []
        for segment in climate_summary.split(','):
            if '°C' in segment:
                temp_range = segment.split(':')[1].strip() if ':' in segment else segment
                temp_parts = temp_range.replace('°C', '').split('-')
                if len(temp_parts) == 2:
                    try:
                        temps.append((int(temp_parts[0]), int(temp_parts[1])))
                    except:
                        pass

        min_temp = min([t[0] for t in temps]) if temps else 10
        max_temp = max([t[1] for t in temps]) if temps else 25

        # Extract item lists from prompt
        must_pack_items = []
        optional_items = []

        try:
            # Parse JSON from prompt
            if "Must Pack Items:" in prompt:
                must_section = prompt.split("Must Pack Items:")[1].split("Optional Items:")[0]
                must_pack_items = json.loads(must_section.strip())

            if "Optional Items:" in prompt:
                opt_section = prompt.split("Optional Items:")[1].split("Rules:")[0]
                optional_items = json.loads(opt_section.strip())
        except:
            pass

        # Filter logic
        validated_must = []
        validated_opt = []

        for item in must_pack_items:
            item_name = item['name']
            item_tags = item.get('tags', [])

            # Always keep essentials
            if any(tag in item_tags for tag in ['essential', 'underwear']):
                validated_must.append(item_name)
                continue

            # Check temperature appropriateness
            item_temp_range = item.get('temp_range', '0-100°C')
            item_min, item_max = 0, 100
            try:
                parts = item_temp_range.replace('°C', '').split('-')
                item_min = int(parts[0])
                item_max = int(parts[1])
            except:
                pass

            # Filter out inappropriate items
            # Skip swimsuit if too cold
            if 'swimsuit' in item_name.lower() or 'swim' in ' '.join(item_tags):
                if max_temp < 18:  # Too cold for swimming
                    continue

            # Skip heavy winter gear if too warm
            if any(tag in item_tags for tag in ['skiing', 'snow', 'very_cold']):
                if min_temp > 10 and 'skiing' not in activities:  # Warm weather, no skiing
                    continue

            # Skip ski gear if not skiing
            if 'ski' in item_name.lower() and 'skiing' not in activities:
                continue

            # Skip beach items if no beach activity
            if 'beach' in item_tags and 'beach' not in activities and max_temp < 20:
                continue

            # Check if item's temp range overlaps with trip temps
            if item_max < min_temp - 10 or item_min > max_temp + 10:
                # Item is way outside temperature range
                continue

            validated_must.append(item_name)

        # Validate optional items with stricter criteria
        for item in optional_items:
            item_name = item['name']
            item_tags = item.get('tags', [])

            # Parse item temp range
            item_temp_range = item.get('temp_range', '0-100°C')
            item_min, item_max = 0, 100
            try:
                parts = item_temp_range.replace('°C', '').split('-')
                item_min = int(parts[0])
                item_max = int(parts[1])
            except:
                pass

            # Skip swimsuit if too cold (25°C threshold for comfortable swimming)
            if 'swimsuit' in item_name.lower() or 'swim' in ' '.join(item_tags):
                if max_temp < 25:
                    continue

            # Skip ski gear if not skiing
            if 'ski' in item_name.lower() and 'skiing' not in activities:
                continue

            # Skip heavy winter if warm
            if any(tag in item_tags for tag in ['skiing', 'snow', 'very_cold']) and min_temp > 5:
                continue

            # Skip beach items if cold
            if 'beach' in item_tags and max_temp < 22:
                continue

            # Check if item's temp range overlaps with trip - stricter for optional
            if item_max < min_temp - 5 or item_min > max_temp + 5:
                continue

            validated_opt.append(item_name)

        return {
            "validated_must_pack": validated_must,
            "validated_optional": validated_opt
        }

    def _get_mock_brainwaves(self, prompt: str) -> List[Dict[str, Any]]:
        """Provide high-energy AI concepts without needing Gemini"""
        city = "your route"
        if "Destinations:" in prompt:
            try:
                city_line = prompt.split("Destinations:")[1].split("- Activities")[0].strip()
                if city_line:
                    city = city_line.split(",")[0].strip()
            except Exception:
                pass

        return [
            {
                "id": "thermal-shell",
                "title": "Thermal Shell Mode",
                "impact_area": "packing",
                "hook": f"Gemini simulates boarding in {city} and live-adjusts layers before you zip the bag.",
                "wow_factor": "Predictive packing HUD",
                "actions": [
                    "Run a final 60-second bag scan",
                    "See heat-map of outfits per microclimate",
                    "Approve auto-swap suggestions"
                ],
                "ai_leverage": "Gemini cross-checks climate shocks with your wardrobe graph."
            },
            {
                "id": "circadian-reset",
                "title": "Circadian Reset Coach",
                "impact_area": "comfort",
                "hook": "The app choreographs light, hydration, and meals so your body lands already synced.",
                "wow_factor": "Jet-lag autopilot",
                "actions": [
                    "Receive push windows with light cues",
                    "Follow micro-mobility prompts at airports",
                    "Get biomimetic snack recipes"
                ],
                "ai_leverage": "Gemini predicts energy dips using climate + diet data and sequences nudges."
            },
            {
                "id": "street-food-lidar",
                "title": "Street Food LiDAR",
                "impact_area": "food",
                "hook": "Point your camera and Gemini overlays safe-to-try bites that match your dietary guardrails.",
                "wow_factor": "Live AR dietary filter",
                "actions": [
                    "Scan stalls or menus in 3D",
                    "Get allergy + halal overlays instantly",
                    "Save geo-tagged bites to your log"
                ],
                "ai_leverage": "Gemini Vision reads menus + cross-references your diet profile."
            }
        ]

    def _get_mock_structured_response(self, prompt: str) -> Dict:
        """Mock structured response for demo - provides city-specific data"""

        lowered = prompt.lower()

        # Check if this is a packing validation request
        if "packing advisor" in lowered and "validated_must_pack" in prompt:
            return self._get_mock_packing_validation(prompt)

        if "brainwave" in lowered and "wow factor" in lowered:
            return {"brainwaves": self._get_mock_brainwaves(prompt)}

        # Parse city from prompt if possible
        city = "destination"
        if "Destination:" in prompt:
            city = prompt.split("Destination:")[1].split("\n")[0].strip()

        # Parse dietary needs
        needs_halal = "needs halal" in prompt.lower()
        is_veg = "vegetarian" in prompt.lower() or "vegan" in prompt.lower()
        avoids_pork = "no pork" in prompt.lower()

        # City-specific data
        city_lower = city.lower()

        # Default values
        halal_avail = "medium"
        veg_avail = "medium"
        safe_cuisines = [f"International restaurants in {city}", "Hotel dining with dietary options"]
        local_risks = ["Always ask about ingredients", "Specify dietary restrictions clearly"]
        cultural_notes = "Research local dining customs before arrival."
        comparison = "Food options differ from home, but major cities have diverse choices."

        # Middle East / Muslim-majority countries
        if any(x in city_lower for x in ["dubai", "istanbul", "cairo", "kuala lumpur", "jakarta", "riyadh", "doha", "muscat"]):
            halal_avail = "high"
            veg_avail = "medium"
            safe_cuisines = [
                f"Local {city} cuisine (mostly halal)",
                "Middle Eastern restaurants",
                "Turkish kebab houses"
            ]
            local_risks = ["Halal is widely available", "Ask about alcohol in sauces"]
            cultural_notes = f"Halal food is the norm in {city}. Modest dress appreciated in local restaurants."
            comparison = "You'll find familiar halal options and Middle Eastern flavors readily available."

        # South/Southeast Asia
        elif any(x in city_lower for x in ["delhi", "mumbai", "bangkok", "singapore", "colombo", "kathmandu"]):
            halal_avail = "high" if "singapore" in city_lower or "mumbai" in city_lower else "medium"
            veg_avail = "high"
            safe_cuisines = [
                f"Indian vegetarian restaurants",
                f"Local {city} cuisine with veg options",
                "Southeast Asian street food (check ingredients)"
            ]
            local_risks = ["Street food may contain fish sauce" if "bangkok" in city_lower else "Ghee (butter) common in vegetarian dishes"]
            cultural_notes = f"Vegetarian options abundant in {city}. Use right hand for eating if local custom."
            comparison = "Excellent vegetarian variety, spice levels may differ from home."

        # East Asia
        elif any(x in city_lower for x in ["tokyo", "seoul", "beijing", "shanghai", "taipei", "hong kong", "osaka"]):
            halal_avail = "low"
            veg_avail = "low"
            safe_cuisines = [
                "International hotel restaurants",
                "Vegetarian Buddhist temples (if veg)",
                "Sushi (pescatarian option)" if not is_veg else "Vegetable sushi restaurants"
            ]
            local_risks = ["Pork and alcohol in many dishes", "Fish-based broths common", "Limited halal options"]
            cultural_notes = f"Dining etiquette important in {city}. Slurping noodles is acceptable. No tipping."
            comparison = "Very different cuisine from home. Prepare for limited halal/veg options outside major hotels."

        # Europe
        elif any(x in city_lower for x in ["london", "paris", "berlin", "rome", "madrid", "amsterdam", "barcelona", "vienna"]):
            halal_avail = "medium" if any(x in city_lower for x in ["london", "paris", "berlin"]) else "low"
            veg_avail = "high"
            safe_cuisines = [
                f"Turkish/Middle Eastern restaurants in {city}",
                "Mediterranean cuisine",
                f"International vegetarian cafes"
            ]
            local_risks = ["Pork common in European cuisine", "Wine used in cooking", "Check for halal certification"]
            cultural_notes = f"Tipping 5-10% customary in {city}. Many restaurants have English menus."
            comparison = "Different flavors but good variety. Major cities have halal/veg options in specific neighborhoods."

        # Americas
        elif any(x in city_lower for x in ["new york", "los angeles", "chicago", "toronto", "vancouver", "mexico city", "sao paulo"]):
            halal_avail = "medium"
            veg_avail = "high"
            safe_cuisines = [
                f"Diverse international restaurants in {city}",
                "Middle Eastern/Mediterranean",
                "Vegan/vegetarian dedicated restaurants"
            ]
            local_risks = ["Alcohol in some sauces", "Large portion sizes", "Verify halal certification"]
            cultural_notes = f"Tipping 15-20% expected in {city}. Very diverse food scene."
            comparison = "Multicultural dining with many familiar options. Easy to find halal/veg if you know where to look."

        # Australia/NZ
        elif any(x in city_lower for x in ["sydney", "melbourne", "auckland", "brisbane"]):
            halal_avail = "medium"
            veg_avail = "high"
            safe_cuisines = [
                f"Middle Eastern restaurants in {city}",
                "Asian fusion cuisine",
                "Vegetarian/vegan cafes"
            ]
            local_risks = ["Limited halal in suburbs", "Seafood very common"]
            cultural_notes = f"Casual dining culture in {city}. No tipping required."
            comparison = "Western cuisine with Asian influences. Growing halal/veg scene in major areas."

        return {
            "city": city,
            "halal_availability": halal_avail,
            "veg_availability": veg_avail,
            "safe_cuisines": safe_cuisines[:3],
            "local_risks": local_risks[:3],
            "search_terms": [
                f"halal restaurant {city}" if needs_halal else f"vegetarian {city}",
                f"{city} dietary restrictions",
                f"muslim-friendly {city}" if needs_halal else f"vegan options {city}"
            ],
            "cultural_notes": cultural_notes,
            "comparison_to_origin": comparison
        }

    def _get_mock_text_response(self, prompt: str) -> str:
        """Mock text response for demo"""
        if "packing summary" in prompt.lower():
            # Extract activities from prompt
            activities_text = ""
            if "Activities:" in prompt:
                activities_line = prompt.split("Activities:")[1].split("\n")[0].strip()
                activities_text = activities_line

            # Generate activity-specific summary
            if "beach" in activities_text.lower() or "swimming" in activities_text.lower():
                return f"Your packing list is optimized for {activities_text} with beach essentials and sun protection. We've balanced comfort items with luggage weight to keep you light and prepared."
            elif "skiing" in activities_text.lower() or "snow" in activities_text.lower():
                return f"Perfect for {activities_text}! Your packing includes cold-weather essentials, with heavy ski gear marked for local rental to save luggage space."
            elif "hiking" in activities_text.lower() or "outdoor" in activities_text.lower():
                return f"Optimized for {activities_text} with versatile layers and outdoor gear. We've prioritized functional items that work across different weather conditions."
            elif "business" in activities_text.lower():
                return f"Your professional travel essentials for {activities_text} include formal attire and versatile pieces. We've kept it minimal while ensuring you're meeting-ready."
            else:
                return f"Your packing list is customized for {activities_text if activities_text else 'your trip'}, balancing comfort with practicality. We've optimized for the climate while keeping luggage manageable."
        elif "plane outfit" in prompt.lower():
            return "- Wear comfortable layers starting with a breathable base\n- Bring a light jacket for the cabin\n- Wear your bulkiest shoes to save luggage space\n- Pack a scarf for warmth and versatility"
        elif "comfort summary" in prompt.lower():
            return "Your trip spans varied climates, so we recommend moisturizer and sun protection. The items in your comfort kit will help you stay comfortable throughout your journey."
        else:
            return "Travel smart and stay comfortable!"
