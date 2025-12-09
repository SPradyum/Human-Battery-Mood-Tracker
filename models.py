from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional


@dataclass
class Session:
    id: Optional[int]
    activity_name: str
    category: str
    session_date: date
    start_time: str          # "HH:MM"
    end_time: str            # "HH:MM"
    duration_minutes: int
    energy_effect: int       # -2 (very draining) .. +2 (highly recharging)
    mood_before: int         # 1..10
    mood_after: int          # 1..10
    notes: str = ""


DEFAULT_CATEGORIES = [
    "Study / Work",
    "Physical (Gym / Sports)",
    "Social",
    "Screen / Entertainment",
    "Rest / Sleep",
    "Chores / Errands",
    "Creative",
    "Other",
]

ENERGY_LABELS = {
    -2: "Very Draining",
    -1: "Draining",
    0: "Neutral",
    1: "Recharging",
    2: "Highly Recharging",
}
