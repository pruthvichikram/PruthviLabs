"""Offline itinerary planner using a small editable sample dataset."""
from dataclasses import dataclass, asdict

DESTINATIONS = {
    "goa": {
        "daily_budget_inr": [1800, 3500],
        "activities": [
            {"name": "Beach walk and sunrise", "interest": "nature", "slot": "Morning"},
            {"name": "Local heritage area", "interest": "culture", "slot": "Morning"},
            {"name": "Regional cuisine experience", "interest": "food", "slot": "Afternoon"},
            {"name": "Fort or viewpoint visit", "interest": "history", "slot": "Afternoon"},
            {"name": "Sunset by the coast", "interest": "nature", "slot": "Evening"},
            {"name": "Local market exploration", "interest": "shopping", "slot": "Evening"},
        ],
    },
    "nagpur": {
        "daily_budget_inr": [1200, 2500],
        "activities": [
            {"name": "Ambazari Lake area", "interest": "nature", "slot": "Morning"},
            {"name": "Deekshabhoomi visit", "interest": "culture", "slot": "Morning"},
            {"name": "Try local Saoji cuisine", "interest": "food", "slot": "Afternoon"},
            {"name": "Central Museum", "interest": "history", "slot": "Afternoon"},
            {"name": "Japanese Rose Garden", "interest": "nature", "slot": "Evening"},
            {"name": "Local market visit", "interest": "shopping", "slot": "Evening"},
        ],
    },
}

@dataclass
class Itinerary:
    destination: str
    days: int
    interests: list[str]
    estimated_budget_inr: dict
    schedule: list[dict]

def build_itinerary(destination: str, days: int, interests: list[str]) -> Itinerary:
    key = destination.strip().lower()
    if key not in DESTINATIONS:
        raise ValueError(f"Destination not in sample dataset. Choose: {', '.join(DESTINATIONS)}")
    if not 1 <= days <= 14:
        raise ValueError("Trip length must be between 1 and 14 days")
    interests = [i.strip().lower() for i in interests if i.strip()]
    data = DESTINATIONS[key]
    matches = [a for a in data["activities"] if not interests or a["interest"] in interests]
    if not matches:
        raise ValueError("No sample activities match those interests. Try nature, food, culture, history, shopping.")
    schedule = []
    for day in range(1, days + 1):
        for slot in ("Morning", "Afternoon", "Evening"):
            choices = [a for a in matches if a["slot"] == slot]
            if choices:
                activity = choices[(day - 1) % len(choices)]
                schedule.append({"day": day, "slot": slot, **activity})
    low, high = data["daily_budget_inr"]
    return Itinerary(key.title(), days, interests, {"low": low * days, "high": high * days}, schedule)
