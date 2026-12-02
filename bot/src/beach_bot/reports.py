"""The day's reports and measurements, as the scorer reads them (forecast.load_data fetches them)."""

import re
from dataclasses import dataclass, field


@dataclass
class Reports:
    """Today's reports and measurements: Beachwatch's pollution forecasts by site name (fresh_forecasts), the
    lifeguards' morning reports by their feed title (Beach.lifeguard), the council's status for each beach and
    rockpool (council_statuses), and the last day of wave buoy readings (buoy_readings). Empty when a feed's down,
    and in tests that don't need them."""

    beachwatch: dict = field(default_factory=dict)
    lifeguards: dict = field(default_factory=dict)
    council: dict = field(default_factory=lambda: {"beaches": {}, "pools": {}})
    buoys: list = field(default_factory=list)


def council_name(name):
    """Northern Beaches Council's names against ours: "Manly Beach" and "Manly", "Fairy Bower Rockpool" and "Fairy
    Bower", "Paradise Beach" and "Paradise Beach Baths"."""
    n = re.sub(r"\s+", " ", name.strip().lower())
    return re.sub(r" (beach|rockpool|rock pool|baths)$", "", n)
