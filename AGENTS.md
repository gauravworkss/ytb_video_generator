# Java/Spring Boot Daily Short Video Workflow

## Project Structure

```
├── AGENTS.md              # This file
├── config.json            # Central config (API keys, schedule, output prefs)
├── daily_checklist.md     # Daily execution steps (30-45 min)
├── generator.py           # Main CLI tool: topic → script → video render JSON
├── topics/                # Topic databases (JSON arrays)
│   ├── java8.json
│   └── springboot3.json
├── hooks/hooks.json       # Viral hook templates & style guide
├── templates/             # Script & render templates
│   ├── script_schema.json
│   └── video_render.json
├── n8n/                   # n8n workflow exports for cross-posting
└── media/                 # Output: rendered scripts, thumbnails
```

## How to Run

```bash
# Generate today's script (picks next pending topic)
python generator.py generate

# Generate + produce code screenshot HTML for X/LinkedIn
python generator.py generate --capture

# Generate + output JSON2Video render payload
python generator.py generate --render

# Generate all outputs at once
python generator.py generate --render --capture

# List topics by status
python generator.py status

# Add a new topic
python generator.py add "title" --category java8 --difficulty intermediate

# Mark topic as published
python generator.py done <topic-id>
```

## File Conventions

### Event Streaming, Hibernate, SQL, Kafka, AWS
- topics get a new `topics/<name>.json` file
- Each entry: `{ "id", "title", "category", "difficulty", "hook_style", "code_snippet", "status", "tags" }`
- Status lifecycle: `pending` → `scripted` → `recorded` → `published`
- `config.json` controls which topic files are active in `topic_files` array

### Script Generation
- Scripts are rendered from `templates/script_schema.json` as 4 acts:
  1. Hook (0-3s)
  2. Problem (3-15s)
  3. Solution (15-45s)
  4. Pro Tip + CTA (45-60s)
- Hook style is chosen from `hooks/hooks.json` based on topic `hook_style` field (or auto-picked)

### Video Rendering
- `generator.py generate --render` outputs a JSON payload for **JSON2Video API** by default.
- Set `render_api: "shotstack"` in `config.json` to switch.
- Voiceover: TTS is handled by the render API (ElevenLabs via JSON2Video, or AWS Polly via Shotstack).
- Code screenshots: `generator.py generate --capture` produces a standalone HTML page (with highlight.js syntax highlighting) in `media/`. Open it in a browser and screenshot for X/LinkedIn code posts.

### Cross-Posting (n8n)
- `n8n/publish.json` can be imported into n8n.
- It expects a webhook receiving `{ "video_url", "title", "description", "hashtags" }`.
- Posts to: YouTube Shorts (via YouTube Data API), LinkedIn (via LinkedIn API), X/Twitter (via X API v2).

## API Keys Required
Set in `config.json` or environment variables:
- `RENDER_API_KEY` — JSON2Video or Shotstack
- `YOUTUBE_API_KEY` — YouTube Data API v3
- `LINKEDIN_ACCESS_TOKEN` — LinkedIn API
- `TWITTER_BEARER_TOKEN` — X API v2
- `N8N_WEBHOOK_URL` — optional, for automated publishing

## Topic Addition Workflow
1. Add topic to correct `topics/<category>.json`
2. Set `"status": "pending"` and pick `hook_style` from hooks list
3. Include a `code_snippet` for automatic code image generation
4. Run `python generator.py generate` to produce the script
5. Review, record, render, publish

## Constraints
- Each video must be **≤ 60 seconds**
- Cover **exactly one feature** per video
- One video per day, daily at minimum
