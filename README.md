## LinkedIn Event Content Agent (Cursor-ready)

Generate monthly LinkedIn event posts from a CSV, using configurable templates and optional LLM polishing. Designed to run easily in Cursor.

### Quick start in Cursor
- **Open Terminal** (bottom pane) and run:
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m src.main --input /workspace/data/events.csv --config /workspace/config.yaml --out /workspace/out --month $(date +%Y-%m)
```
- Results go to `out/<event_id>/` as Markdown files (announcement, reminders, thank-you).

### Project structure
- `src/`: CLI and generator logic
- `templates/`: Jinja templates for each post type
- `data/`: CSV with events
- `out/`: Generated content
- `scripts/`: Automation scripts
- `config.yaml`: Brand voice, hashtags, cadence, LLM settings

### Configure
Edit `config.yaml`:
- **brand_voice**: tone, emoji usage, call-to-action style
- **default_hashtags**: appended to every post
- **timezone**: display times in your preferred TZ
- **llm**: set `enabled: true` and provide `OPENAI_API_KEY` to polish copy

### CSV schema (data/events.csv)
Required headers:
- `event_id` (optional; auto-slug from title if empty)
- `title`, `date` (YYYY-MM-DD), `start_time` (HH:MM), `end_time` (HH:MM)
- `timezone`, `location`, `description`, `speakers` (semicolon separated), `registration_url`, `banner_image_path`

### Generate content
```bash
python -m src.main --input /workspace/data/events.csv --config /workspace/config.yaml --out /workspace/out --month 2025-10
```
- Omit `--month` to generate for all events.

### Enable LLM polishing (optional)
- Add `OPENAI_API_KEY` to your environment in Cursor Terminal:
```bash
export OPENAI_API_KEY=sk-...
```
- In `config.yaml`, set:
```yaml
llm:
  enabled: true
  provider: openai
  model: gpt-4o-mini
  temperature: 0.4
  max_tokens: 600
```

### Customize templates
Edit files in `templates/` to change voice and structure:
- `post_announcement.j2`
- `post_reminder_week.j2`
- `post_reminder_day_before.j2`
- `post_thankyou.j2`

Use Jinja variables like `{{ event.title }}`, `{{ event.date_str }}`, `{{ hashtags_line }}`.

### Automate monthly (cron-friendly)
Use the provided script:
```bash
bash /workspace/scripts/run_monthly.sh 2025-10
```
- Add to crontab (example: run on the 1st at 9:05):
```bash
5 9 1 * * bash /workspace/scripts/run_monthly.sh $(date +\%Y-\%m) >> /workspace/out/cron.log 2>&1
```

### Using Cursor effectively
- Keep `README.md`, `config.yaml`, and `templates/` open in the editor.
- Use the Terminal to run the CLI and preview `out/`.
- Ask Cursor to refactor copy or templates inline; regenerate content by re-running the command.

### Notes
- LinkedIn limit is ~3,000 characters; generator trims to a safe budget.
- All output is Markdown you can paste into LinkedIn or schedule with your tool of choice.
