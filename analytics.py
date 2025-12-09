from typing import Dict, Any, List
from models import Session


def compute_daily_summary(sessions: List[Session]) -> Dict[str, Any]:
    """
    Calculate net energy, energy per category, mood change etc.
    """
    if not sessions:
        return {
            "total_minutes": 0,
            "net_energy": 0,
            "avg_energy_per_hour": 0.0,
            "avg_mood_before": None,
            "avg_mood_after": None,
            "avg_mood_change": None,
            "category_energy": {},
        }

    total_minutes = sum(s.duration_minutes for s in sessions)
    net_energy = sum(s.duration_minutes * s.energy_effect for s in sessions)

    # energy per category
    category_energy: Dict[str, int] = {}
    for s in sessions:
        category_energy.setdefault(s.category, 0)
        category_energy[s.category] += s.duration_minutes * s.energy_effect

    avg_mood_before = sum(s.mood_before for s in sessions) / len(sessions)
    avg_mood_after = sum(s.mood_after for s in sessions) / len(sessions)
    avg_mood_change = avg_mood_after - avg_mood_before

    hours = total_minutes / 60.0 if total_minutes > 0 else 1
    avg_energy_per_hour = net_energy / hours if hours > 0 else 0.0

    return {
        "total_minutes": total_minutes,
        "net_energy": net_energy,
        "avg_energy_per_hour": avg_energy_per_hour,
        "avg_mood_before": avg_mood_before,
        "avg_mood_after": avg_mood_after,
        "avg_mood_change": avg_mood_change,
        "category_energy": category_energy,
    }


def qualitative_energy_comment(net_energy: int) -> str:
    if net_energy > 240:  # e.g. 2*60*2
        return "Super recharging day ⚡"
    if net_energy > 60:
        return "Overall positive, you gained energy ✨"
    if net_energy > -60:
        return "Balanced day — energy fairly neutral."
    if net_energy > -240:
        return "A bit draining — consider more breaks or recharge activities."
    return "Very draining day — prioritize recovery and rest. 🛌"
