from typing import List, Tuple
from models.input import Location, TripSegment
from models.internal import TripDay, ClimateShock, ClimateBucket
from services.weather_service import WeatherService
from services.geocoding_service import GeocodingService
from datetime import timedelta

class ClimateEngine:
    def __init__(self, weather_service: WeatherService, geocoding_service: GeocodingService):
        self.weather = weather_service
        self.geocoding = geocoding_service

    async def analyze(
        self,
        origin: Location,
        segments: List[TripSegment]
    ) -> Tuple[List[TripDay], List[ClimateShock]]:
        """
        Returns:
            - daily_climate: day-by-day weather for entire trip
            - climate_shocks: transitions between cities
        """
        # Geocode if needed
        if not origin.lat or not origin.lon:
            origin.lat, origin.lon = await self.geocoding.geocode(origin.city)

        for seg in segments:
            if not seg.lat or not seg.lon:
                seg.lat, seg.lon = await self.geocoding.geocode(seg.city)

        # Fetch weather for each segment
        daily_climate = []
        for seg in segments:
            days = (seg.departure_date - seg.arrival_date).days + 1
            for i in range(days):
                current_date = seg.arrival_date + timedelta(days=i)

                # Fetch weather
                weather_data = await self.weather.get_forecast(seg.lat, seg.lon, current_date)

                # Build TripDay
                trip_day = TripDay(
                    date=current_date,
                    city=seg.city,
                    temp_min=weather_data["temp_min"],
                    temp_max=weather_data["temp_max"],
                    humidity=weather_data["humidity"],
                    rain_prob=weather_data["rain_prob"],
                    uv_index=weather_data["uv_index"],
                    aqi=weather_data.get("aqi"),
                    climate_bucket=self._classify_climate(weather_data["temp_max"])
                )
                daily_climate.append(trip_day)

        # Calculate climate shocks
        climate_shocks = await self._calculate_shocks(origin, segments, daily_climate)

        return daily_climate, climate_shocks

    def _classify_climate(self, temp_max: float) -> ClimateBucket:
        """Classify temperature into bucket"""
        if temp_max < 0:
            return ClimateBucket.VERY_COLD
        elif temp_max < 10:
            return ClimateBucket.COLD
        elif temp_max < 18:
            return ClimateBucket.COOL
        elif temp_max < 25:
            return ClimateBucket.MILD
        else:
            return ClimateBucket.HOT

    async def _calculate_shocks(
        self,
        origin: Location,
        segments: List[TripSegment],
        daily_climate: List[TripDay]
    ) -> List[ClimateShock]:
        """Calculate climate shock between origin and destinations"""
        shocks = []

        # Get origin climate (use current weather)
        origin_weather = await self.weather.get_forecast(origin.lat, origin.lon, segments[0].arrival_date)
        origin_temp = origin_weather["temp_max"]
        origin_humidity = origin_weather["humidity"]

        for seg in segments:
            # Get avg climate for this segment
            seg_days = [day for day in daily_climate if day.city == seg.city]
            if not seg_days:
                continue

            avg_temp = sum(day.temp_max for day in seg_days) / len(seg_days)
            avg_humidity = sum(day.humidity for day in seg_days) / len(seg_days)

            temp_delta = avg_temp - origin_temp
            humidity_delta = avg_humidity - origin_humidity

            # Severity
            severity = "low"
            if abs(temp_delta) > 20 or abs(humidity_delta) > 40:
                severity = "high"
            elif abs(temp_delta) > 10 or abs(humidity_delta) > 25:
                severity = "moderate"

            shock = ClimateShock(
                from_city=origin.city,
                to_city=seg.city,
                temp_delta=round(temp_delta, 1),
                humidity_delta=round(humidity_delta, 1),
                severity=severity
            )
            shocks.append(shock)

        return shocks
