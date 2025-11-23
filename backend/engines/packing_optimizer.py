from dataclasses import dataclass
from typing import Dict, List, Set, Tuple

from models.internal import ClothingItem, PackingCategory, PackingItem, TripDay


@dataclass
class Requirement:
    label: str
    temp_min: float
    temp_max: float
    activity_tag: str
    needs_rain: bool
    priority: float


class PackingOptimizer:
    """Rule-based optimizer that builds a climate + activity aware capsule wardrobe."""

    def __init__(self, catalog: List[ClothingItem]):
        self.catalog = catalog

    def optimize(
        self,
        daily_climate: List[TripDay],
        activities: List[str],
        luggage_limit_kg: float,
    ) -> Tuple[List[PackingItem], List[PackingItem], List[PackingItem]]:
        requirements = self._build_requirements(daily_climate, activities)
        foundation, foundation_weight = self._select_foundation_items(luggage_limit_kg)

        prioritized_items = self._score_catalog(requirements, activities)
        must_pack, total_weight = self._assemble_capsule(
            prioritized_items, requirements, luggage_limit_kg, foundation, foundation_weight
        )

        must_pack, rent_or_buy = self._trim_with_rentals(must_pack, luggage_limit_kg)

        optional = self._curate_optional_items(
            must_pack, luggage_limit_kg - sum(item.item.weight_kg for item in must_pack), requirements
        )

        return must_pack, optional, rent_or_buy

    def _build_requirements(self, daily_climate: List[TripDay], activities: List[str]) -> List[Requirement]:
        if not daily_climate:
            # default mild climate requirement
            return [
                Requirement(
                    label="mild-day",
                    temp_min=15,
                    temp_max=26,
                    activity_tag="general",
                    needs_rain=False,
                    priority=1.0,
                )
            ]

        buckets: Dict[str, Dict[str, float]] = {}
        for day in daily_climate:
            bucket = day.climate_bucket.value
            stats = buckets.setdefault(
                bucket,
                {
                    "min": day.temp_min,
                    "max": day.temp_max,
                    "humidity": day.humidity,
                    "rain_hit": 0,
                    "count": 0,
                },
            )
            stats["min"] = min(stats["min"], day.temp_min)
            stats["max"] = max(stats["max"], day.temp_max)
            stats["humidity"] += day.humidity
            stats["count"] += 1
            if day.rain_prob > 0.35:
                stats["rain_hit"] += 1

        if not buckets:
            return []

        activity_tags = activities or ["general"]
        requirements: List[Requirement] = []
        for bucket, stats in buckets.items():
            needs_rain = stats["rain_hit"] > 0
            avg_humidity = stats["humidity"] / max(stats["count"], 1)
            for tag in activity_tags:
                priority = 1.0
                if bucket in {"very_cold", "hot"}:
                    priority += 0.3
                if tag not in {"general", ""}:
                    priority += 0.2
                if needs_rain or avg_humidity > 70:
                    priority += 0.1

                requirements.append(
                    Requirement(
                        label=f"{bucket}-{tag}",
                        temp_min=stats["min"],
                        temp_max=stats["max"],
                        activity_tag=tag or "general",
                        needs_rain=needs_rain,
                        priority=priority,
                    )
                )

        return requirements

    def _select_foundation_items(self, luggage_limit: float) -> Tuple[List[PackingItem], float]:
        essentials: List[PackingItem] = []
        weight = 0.0
        added: Set[str] = set()

        for item in self.catalog:
            if item.name in added:
                continue
            if any(tag in item.tags for tag in ("underwear", "base_layer", "sleepwear", "socks")):
                essentials.append(
                    PackingItem(
                        item=item,
                        category=PackingCategory.MUST_PACK,
                        rationale="Essential base layer for hygiene and layering",
                    )
                )
                added.add(item.name)
                weight += item.weight_kg
            if weight >= max(luggage_limit * 0.25, 4):
                break

        return essentials, weight

    def _score_catalog(self, requirements: List[Requirement], activities: List[str]) -> List[Tuple[ClothingItem, float, List[int]]]:
        scored: List[Tuple[ClothingItem, float, List[int]]] = []
        for item in self.catalog:
            coverage_indexes: List[int] = []
            activity_bonus = 1.0 + (0.3 if set(activities) & set(item.tags) else 0)

            for idx, req in enumerate(requirements):
                temperature_match = not (item.temp_max < req.temp_min or item.temp_min > req.temp_max)
                tag_match = req.activity_tag == "general" or req.activity_tag in item.tags or "versatile" in item.tags
                rain_ok = True if not req.needs_rain else "rainproof" in item.tags or "waterproof" in item.tags

                if temperature_match and tag_match and rain_ok:
                    coverage_indexes.append(idx)

            if not coverage_indexes:
                continue

            coverage_score = sum(requirements[idx].priority for idx in coverage_indexes)
            weight_penalty = 1 + (item.weight_kg / 8)
            versatility = 1.2 if "versatile" in item.tags else 1.0
            final_score = (coverage_score * activity_bonus * versatility) / weight_penalty
            scored.append((item, final_score, coverage_indexes))

        scored.sort(key=lambda tup: tup[1], reverse=True)
        return scored

    def _assemble_capsule(
        self,
        prioritized_items: List[Tuple[ClothingItem, float, List[int]]],
        requirements: List[Requirement],
        luggage_limit: float,
        foundation: List[PackingItem],
        foundation_weight: float,
    ) -> Tuple[List[PackingItem], float]:
        must_pack = list(foundation)
        current_weight = foundation_weight
        covered: Set[int] = set()

        for item, _, coverage in prioritized_items:
            if current_weight + item.weight_kg > luggage_limit * 1.1:
                continue

            uncovered_hits = [idx for idx in coverage if idx not in covered]
            if not uncovered_hits:
                continue

            reason_fragments = []
            sample_req = requirements[uncovered_hits[0]]
            reason_fragments.append(f"covers {sample_req.label.replace('-', ' ')} temps")
            if sample_req.needs_rain and ("rainproof" in item.tags or "waterproof" in item.tags):
                reason_fragments.append("handles wet forecasts")
            if any(tag in item.tags for tag in ("versatile", "city", "outdoor")):
                reason_fragments.append("versatile across activities")

            must_pack.append(
                PackingItem(
                    item=item,
                    category=PackingCategory.MUST_PACK,
                    rationale=", ".join(reason_fragments),
                )
            )
            current_weight += item.weight_kg
            covered.update(uncovered_hits)

            if len(covered) == len(requirements):
                break

        return must_pack, current_weight

    def _trim_with_rentals(self, must_pack: List[PackingItem], luggage_limit: float) -> Tuple[List[PackingItem], List[PackingItem]]:
        total_weight = sum(p.item.weight_kg for p in must_pack)
        if total_weight <= luggage_limit:
            return must_pack, []

        rent_or_buy: List[PackingItem] = []
        kept: List[PackingItem] = []

        # Sort by heaviness and whether item can be rented
        candidates = sorted(must_pack, key=lambda p: (not p.item.rental_possible, -p.item.weight_kg))
        for packing_item in candidates:
            tentative_weight = sum(p.item.weight_kg for p in kept)
            if tentative_weight + packing_item.item.weight_kg <= luggage_limit:
                kept.append(packing_item)
            elif packing_item.item.rental_possible:
                rent_or_buy.append(
                    PackingItem(
                        item=packing_item.item,
                        category=PackingCategory.RENT_OR_BUY,
                        rationale="Heavy gear suggested for rental to stay under luggage limit",
                    )
                )
            else:
                kept.append(packing_item)  # can't rent -> must stay even if overweight

        # If still overweight, mark final heaviest versatile item as optional
        total_after = sum(p.item.weight_kg for p in kept)
        if total_after > luggage_limit:
            kept.sort(key=lambda p: p.item.weight_kg, reverse=True)
            while kept and total_after > luggage_limit:
                candidate = kept[0]
                if candidate.item.rental_possible:
                    rent_or_buy.append(
                        PackingItem(
                            item=candidate.item,
                            category=PackingCategory.RENT_OR_BUY,
                            rationale="Moved to rental to resolve overweight warning",
                        )
                    )
                    kept.pop(0)
                    total_after = sum(p.item.weight_kg for p in kept)
                else:
                    break

        return kept, rent_or_buy

    def _curate_optional_items(
        self,
        must_pack: List[PackingItem],
        remaining_weight: float,
        requirements: List[Requirement],
    ) -> List[PackingItem]:
        if remaining_weight <= 1:
            return []

        packed_names = {p.item.name for p in must_pack}
        climate_span = (
            min(req.temp_min for req in requirements) if requirements else 10,
            max(req.temp_max for req in requirements) if requirements else 28,
        )

        optional_candidates = []
        for item in self.catalog:
            if item.name in packed_names:
                continue
            if "statement" in item.tags or "dress" in item.tags or "comfort" in item.tags:
                optional_candidates.append(item)
            elif climate_span[0] < 5 and "thermal" in item.tags:
                optional_candidates.append(item)

        optional: List[PackingItem] = []
        weight_used = 0.0
        optional_candidates.sort(key=lambda i: i.weight_kg)

        for item in optional_candidates:
            if weight_used + item.weight_kg > remaining_weight:
                continue
            optional.append(
                PackingItem(
                    item=item,
                    category=PackingCategory.OPTIONAL,
                    rationale="Bonus comfort / style piece if weight allows",
                )
            )
            weight_used += item.weight_kg

        return optional
