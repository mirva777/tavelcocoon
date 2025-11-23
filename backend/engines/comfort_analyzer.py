from typing import List, Tuple, Optional
from models.internal import TripDay, ComfortRisk, ComfortKitItem
from services.image_analysis import ImageAnalyzer

class ComfortAnalyzer:
    def __init__(self, image_analyzer: ImageAnalyzer):
        self.image_analyzer = image_analyzer

    async def analyze(
        self,
        daily_climate: List[TripDay],
        selfie_base64: Optional[str] = None
    ) -> Tuple[ComfortRisk, List[ComfortKitItem]]:
        """
        Returns comfort risks and recommended kit items
        """
        # Analyze climate risks
        avg_humidity = sum(day.humidity for day in daily_climate) / len(daily_climate)
        max_uv = max(day.uv_index for day in daily_climate)
        min_humidity = min(day.humidity for day in daily_climate)

        # Skin metrics from selfie (optional)
        skin_dryness_base = 0.5
        lip_dryness_base = 0.5

        if selfie_base64:
            skin_metrics = await self.image_analyzer.analyze_skin(selfie_base64)
            skin_dryness_base = skin_metrics.get("dryness", 0.5)
            lip_dryness_base = skin_metrics.get("lip_dryness", 0.5)

        # Calculate risks
        skin_dryness = self._calculate_dryness_risk(avg_humidity, skin_dryness_base)
        lip_dryness = self._calculate_dryness_risk(min_humidity, lip_dryness_base)
        uv_risk = min(1.0, max_uv / 11.0)  # UV index 0-11
        throat_dryness = max(0.0, 1.0 - (avg_humidity / 100.0))

        # Remove throat_dryness - use skin_dryness for overall dryness indicator
        risks = ComfortRisk(
            skin_dryness=round(skin_dryness, 2),
            lip_dryness=round(lip_dryness, 2),
            uv_risk=round(uv_risk, 2),
            throat_dryness=round(skin_dryness, 2)  # Use skin dryness as proxy
        )

        # Build kit
        kit_items = []

        if lip_dryness > 0.4:
            kit_items.append(ComfortKitItem(
                name="Lip balm (SPF 15+)",
                reason=f"Low humidity ({min_humidity:.0f}%) can cause chapped lips"
            ))

        if skin_dryness > 0.5:
            intensity = "rich" if skin_dryness > 0.7 else "light"
            kit_items.append(ComfortKitItem(
                name=f"Moisturizer ({intensity})",
                reason=f"Climate may dry out skin (avg humidity {avg_humidity:.0f}%)"
            ))

        if uv_risk > 0.5:
            spf = "50+" if uv_risk > 0.7 else "30"
            kit_items.append(ComfortKitItem(
                name=f"Sunscreen SPF {spf}",
                reason=f"High UV exposure (index {max_uv:.1f})"
            ))

        kit_items.append(ComfortKitItem(
            name="Reusable water bottle",
            reason="Stay hydrated across different climates"
        ))

        if throat_dryness > 0.6:
            kit_items.append(ComfortKitItem(
                name="Saline nasal spray",
                reason="Very dry air can irritate sinuses"
            ))

        return risks, kit_items

    def _calculate_dryness_risk(self, humidity: float, base_dryness: float) -> float:
        """Combine climate humidity with baseline skin dryness"""
        humidity_factor = 1.0 - (humidity / 100.0)
        return min(1.0, base_dryness * 0.5 + humidity_factor * 0.5)
