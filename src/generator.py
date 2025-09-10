import os
from typing import Dict
from jinja2 import Environment, FileSystemLoader, select_autoescape

from .utils import (
    slugify,
    build_event_enriched,
    safe_truncate,
)
from .llm import polish_with_llm


class ContentGenerator:
    def __init__(self, config: dict) -> None:
        self.config = config or {}

        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        templates_dir = os.path.join(project_root, "templates")
        self.env = Environment(
            loader=FileSystemLoader(templates_dir),
            autoescape=select_autoescape(disabled_extensions=(".j2",), default=False),
            trim_blocks=True,
            lstrip_blocks=True,
        )

    def _render(self, template_name: str, context: Dict) -> str:
        template = self.env.get_template(template_name)
        return template.render(**context)

    def generate_for_event(self, event_in: dict) -> dict:
        event = build_event_enriched(event_in, self.config)
        event_id = event.get("event_id") or slugify(event.get("title", "event"))

        hashtags = self.config.get("default_hashtags", [])
        hashtags_line = " ".join([h if h.startswith("#") else f"#{h}" for h in hashtags])

        context = {
            "event": event,
            "company_name": self.config.get("company_name", ""),
            "hashtags_line": hashtags_line,
            "cta_style": self.config.get("brand_voice", {}).get("cta_style", "Register now"),
            "use_emojis": bool(self.config.get("brand_voice", {}).get("emojis", True)),
        }

        posts = {
            "announcement": self._render("post_announcement.j2", context),
            "reminder_week": self._render("post_reminder_week.j2", context),
            "reminder_day_before": self._render("post_reminder_day_before.j2", context),
            "thankyou": self._render("post_thankyou.j2", context),
        }

        # Optional LLM polish
        if self.config.get("llm", {}).get("enabled"):
            system_prompt = (
                "You are a senior B2B social media copywriter. Tighten copy for LinkedIn, "
                "keep voice on-brand, add subtle energy, stay under 2800 characters."
            )
            model = self.config.get("llm", {}).get("model", "gpt-4o-mini")
            temperature = float(self.config.get("llm", {}).get("temperature", 0.4))
            max_tokens = int(self.config.get("llm", {}).get("max_tokens", 600))
            polished = {}
            for name, text in posts.items():
                improved = polish_with_llm(
                    text,
                    system_prompt=system_prompt,
                    model=model,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                polished[name] = improved if improved else text
            posts = polished

        # Ensure LinkedIn safe length
        budget = int(self.config.get("character_budget", 2800))
        posts = {k: safe_truncate(v, budget) for k, v in posts.items()}

        return {
            "event_id": event_id,
            "event": event,
            "posts": posts,
        }