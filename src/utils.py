import csv
import os
import re
from datetime import datetime
from typing import List, Dict
from dateutil import tz


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = re.sub(r"-+", "-", value)
    return value.strip("-")


def read_events_csv(path: str) -> List[Dict]:
    events: List[Dict] = []
    with open(path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            events.append({k.strip(): (v or "").strip() for k, v in row.items()})
    return events


def to_display_time(date_str: str, time_str: str, from_tz: str, to_tz: str) -> str:
    from_zone = tz.gettz(from_tz)
    to_zone = tz.gettz(to_tz)
    dt = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
    dt = dt.replace(tzinfo=from_zone)
    local = dt.astimezone(to_zone)
    return local.strftime("%b %d, %Y • %I:%M %p %Z")


def build_event_enriched(event: Dict, config: Dict) -> Dict:
    timezone_default = config.get("timezone", "UTC")
    display_tz = config.get("display_timezone", timezone_default)

    date_str = event.get("date", "")
    start_time = event.get("start_time", "")
    end_time = event.get("end_time", "")
    event_tz = event.get("timezone", timezone_default)

    start_display = to_display_time(date_str, start_time, event_tz, display_tz) if date_str and start_time else ""
    end_display = to_display_time(date_str, end_time, event_tz, display_tz) if date_str and end_time else ""

    speakers_raw = event.get("speakers", "")
    speakers = [s.strip() for s in speakers_raw.split(";") if s.strip()]

    description = event.get("description", "")

    enriched = {
        **event,
        "event_id": event.get("event_id") or slugify(event.get("title", "event")),
        "date_str": date_str,
        "start_time_str": start_time,
        "end_time_str": end_time,
        "start_display": start_display,
        "end_display": end_display,
        "speakers_list": speakers,
        "description": description,
    }
    return enriched


def safe_truncate(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    hard = text[: limit - 1]
    cutoff = hard.rfind(" ")
    if cutoff == -1:
        return hard + "…"
    return hard[:cutoff] + "…"