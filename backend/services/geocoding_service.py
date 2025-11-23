import httpx
from typing import Tuple

class GeocodingService:
    def __init__(self):
        # Using Nominatim (OpenStreetMap) - free, no API key required
        self.base_url = "https://nominatim.openstreetmap.org"

    async def geocode(self, city: str) -> Tuple[float, float]:
        """
        Convert city name to lat/lon coordinates
        Returns: (lat, lon)
        """
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.base_url}/search",
                    params={
                        "q": city,
                        "format": "json",
                        "limit": 1
                    },
                    headers={"User-Agent": "BodyComfortTravelPlanner/1.0"}
                )

                data = response.json()

                if data and len(data) > 0:
                    lat = float(data[0]["lat"])
                    lon = float(data[0]["lon"])
                    return lat, lon
                else:
                    # Fallback to defaults if city not found
                    print(f"Warning: Could not geocode {city}, using default coordinates")
                    return 0.0, 0.0

            except Exception as e:
                print(f"Geocoding error for {city}: {e}")
                return 0.0, 0.0
