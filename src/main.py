import argparse
import json
import os
from datetime import datetime
from dateutil import parser as date_parser
import yaml

from .generator import ContentGenerator
from .utils import read_events_csv, ensure_dir


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate LinkedIn event content from CSV")
    parser.add_argument("--input", required=True, help="Absolute path to events CSV")
    parser.add_argument("--config", required=True, help="Absolute path to config.yaml")
    parser.add_argument("--out", required=True, help="Absolute output directory")
    parser.add_argument("--month", required=False, help="Optional filter: YYYY-MM")
    return parser.parse_args()


def load_config(config_path: str) -> dict:
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def filter_events_by_month(events: list[dict], month: str | None) -> list[dict]:
    if not month:
        return events
    target_year, target_month = month.split("-")
    filtered: list[dict] = []
    for event in events:
        event_date = date_parser.parse(event["date"]).date()
        if event_date.year == int(target_year) and event_date.month == int(target_month):
            filtered.append(event)
    return filtered


def main() -> None:
    args = parse_args()

    os.makedirs(args.out, exist_ok=True)

    config = load_config(args.config)
    events = read_events_csv(args.input)
    events = filter_events_by_month(events, args.month)

    if not events:
        print("No events to process for the given filters.")
        return

    generator = ContentGenerator(config=config)

    summary: list[dict] = []
    for event in events:
        result = generator.generate_for_event(event)
        event_dir = os.path.join(args.out, result["event_id"])  # result carries normalized id
        ensure_dir(event_dir)

        for name, content in result["posts"].items():
            file_path = os.path.join(event_dir, f"{name}.md")
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)

        metadata = {
            "event": result["event"],
            "files": sorted([f"{name}.md" for name in result["posts"].keys()]),
            "generated_at": datetime.utcnow().isoformat() + "Z",
        }
        with open(os.path.join(event_dir, "metadata.json"), "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2)

        summary.append({
            "event_id": result["event_id"],
            "title": result["event"]["title"],
            "dir": event_dir,
            "files": metadata["files"],
        })

    print("Generated content for events:")
    for item in summary:
        print(f"- {item['event_id']}: {item['title']} -> {item['dir']} ({', '.join(item['files'])})")


if __name__ == "__main__":
    main()