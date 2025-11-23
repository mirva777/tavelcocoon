import httpx
from datetime import date, datetime, timedelta
from typing import Dict
import os

class WeatherService:
    def __init__(self):
        # Using Open-Meteo (free, no API key required!)
        self.base_url = "https://api.open-meteo.com/v1"

    async def get_forecast(self, lat: float, lon: float, target_date: date) -> Dict:
        """
        Fetch weather forecast for a specific date using Open-Meteo API
        Returns: {temp_min, temp_max, humidity, rain_prob, uv_index, aqi}
        """
        async with httpx.AsyncClient() as client:
            try:
                # Calculate date range (today + 16 days for forecast)
                today = date.today()
                end_date = today + timedelta(days=16)

                # Use forecast if target is within range, otherwise use mock
                if target_date > end_date:
                    print(f"Date {target_date} too far in future, using mock data")
                    return self._get_mock_weather(lat, lon, target_date)

                response = await client.get(
                    f"{self.base_url}/forecast",
                    params={
                        "latitude": lat,
                        "longitude": lon,
                        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,uv_index_max,relative_humidity_2m_mean",
                        "timezone": "auto",
                        "start_date": today.isoformat(),
                        "end_date": end_date.isoformat()
                    },
                    timeout=10.0
                )

                data = response.json()

                # Find the target date in the response
                dates = data["daily"]["time"]
                target_str = target_date.isoformat()

                if target_str in dates:
                    idx = dates.index(target_str)

                    return {
                        "temp_min": data["daily"]["temperature_2m_min"][idx],
                        "temp_max": data["daily"]["temperature_2m_max"][idx],
                        "humidity": data["daily"]["relative_humidity_2m_mean"][idx],
                        "rain_prob": data["daily"]["precipitation_probability_max"][idx] or 0,
                        "uv_index": data["daily"]["uv_index_max"][idx] or 0,
                        "aqi": None
                    }
                else:
                    # Date not in forecast range, use mock
                    return self._get_mock_weather(lat, lon, target_date)

            except Exception as e:
                print(f"Open-Meteo API error: {e}")
                return self._get_mock_weather(lat, lon, target_date)

    def _get_mock_weather(self, lat: float, lon: float, target_date: date) -> Dict:
        """
        Generate realistic mock weather data based on latitude and season
        """
        # Simple seasonal model based on latitude
        month = target_date.month

        # Base temperature on latitude (simplified)
        base_temp = 20 - abs(lat) * 0.3

        # Seasonal adjustment (Northern hemisphere logic)
        # Invert for Southern hemisphere
        hemisphere_factor = 1 if lat >= 0 else -1

        if month in [12, 1, 2]:  # Winter (NH) / Summer (SH)
            temp_max = base_temp + (hemisphere_factor * -8)
        elif month in [6, 7, 8]:  # Summer (NH) / Winter (SH)
            temp_max = base_temp + (hemisphere_factor * 10)
        elif month in [3, 4, 5]:  # Spring (NH) / Fall (SH)
            temp_max = base_temp
        else:  # Fall (NH) / Spring (SH)
            temp_max = base_temp - 2

        temp_min = temp_max - 8

        # Humidity varies by latitude and season
        if abs(lat) < 30:  # Tropical
            humidity = 70 + (month % 3) * 5
        else:
            humidity = 50 + (month % 4) * 5

        # Rain probability
        rain_prob = 20 if month in [3, 4, 5, 9, 10, 11] else 10

        # UV index (higher near equator, higher in summer)
        uv_index = max(1, 8 - abs(lat) / 10 - (1 if month in [12, 1, 2] else 0))

        return {
            "temp_min": round(temp_min, 1),
            "temp_max": round(temp_max, 1),
            "humidity": round(humidity, 1),
            "rain_prob": round(rain_prob, 1),
            "uv_index": round(uv_index, 1),
            "aqi": None
        }
