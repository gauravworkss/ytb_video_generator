# Java & Spring Boot Daily Shorts

Automated workflow for producing daily 60-second short videos covering one Java/Spring Boot feature per video. Generates scripts, viral hooks, video render payloads, and code screenshot pages — ready to publish to YouTube Shorts, LinkedIn, and X/Twitter.

## Quick Start

```bash
# Generate tomorrow's video script + render payload + code screenshot
python generator.py generate --render --capture

# The script picks the next pending topic automatically.
# Output goes to media/YYYYMMDD-<topic-id>-*.json/html
```

## What You Get

| Command | Output |
|---------|--------|
| `generate` | 4-act script (hook → problem → solution → pro-tip + CTA) |
| `generate --render` | JSON2Video API payload (or Shotstack if configured) |
| `generate --capture` | Standalone HTML code screenshot page for social posts |
| `generate --render --capture` | All of the above |
| `status` | All topics grouped by status (pending/scripted/recorded/published) |
| `add "title" --category java8 --difficulty beginner` | Add a new topic |
| `done <topic-id>` | Mark a topic as published |

## Topic Management

Topics live in `topics/` as JSON files. 26 pre-loaded topics covering:

- **Java 8** (14 topics): Lambdas, Streams, Optional, CompletableFuture, Date/Time API, Method References, Default Methods, Parallel Streams, Collectors, flatMap, reduce, Functional Interfaces, Nashorn, Try-with-resources
- **Spring Boot 3** (12 topics): Auto-configuration, Virtual Threads, GraalVM Native Images, Docker Compose, Actuator, ProblemDetails, DevTools, Testing, Observability, ConfigurationProperties, Global Exception Handling

Topics auto-advance: `pending → scripted → recorded → published`

## Script Structure

Each 60-second video follows 4 acts:

| Act | Duration | Content |
|-----|----------|---------|
| Hook | 0-3s | Bold claim / question / anti-pattern reveal |
| Problem | 3-15s | Ugly legacy code with red overlay |
| Solution | 15-45s | Clean code with green highlight + walkthrough |
| Pro Tip + CTA | 45-60s | 1 actionable insight + follow/save/share prompt |

Hook style rotates across 6 categories (negative constraint, transformation, curiosity, anti-pattern, authority, secret shortcut) using templates from `hooks/hooks.json`.

## Project Structure

```
├── AGENTS.md              # Agent instructions
├── config.json            # API keys, schedule, render preferences
├── daily_checklist.md     # 30-45 min daily execution steps
├── generator.py           # CLI tool: topic → script → render → capture
├── topics/                # Topic databases (JSON arrays)
│   ├── java8.json
│   └── springboot3.json
├── hooks/hooks.json       # 30+ viral hook templates across 6 styles
├── templates/             # Script schema & video render reference
├── n8n/publish.json       # n8n workflow for cross-posting
└── media/                 # Generated scripts, render payloads, code HTML
```

## Video Pipeline

1. **Script** — `generator.py` picks the next pending topic, generates a 4-act script with viral hook
2. **Render** — Produces a JSON payload for JSON2Video API (or Shotstack). Payload includes scenes, TTS voiceover, auto-captions
3. **Capture** — Generates a standalone HTML code screenshot page with syntax highlighting (open in browser, screenshot for X/LinkedIn)
4. **Publish** — n8n workflow (`n8n/publish.json`) cross-posts to YouTube Shorts, LinkedIn, and X/Twitter

## Render API

Configured in `config.json`. Default: JSON2Video ($16.95/mo Hobby tier includes TTS + captions). Set `render_api: "shotstack"` to switch.

## Adding New Categories

Create `topics/<category>.json` and add the filename to `config.json` `topic_files` array. The `add` command handles this automatically:

```bash
python generator.py add "Spring Data JPA: Derived Query Methods" --category springboot3 --difficulty intermediate
```

## Required API Keys

Set in `config.json` or environment variables:
- `RENDER_API_KEY` — JSON2Video or Shotstack
- `YOUTUBE_API_KEY` — YouTube Data API v3
- `LINKEDIN_ACCESS_TOKEN` — LinkedIn API
- `TWITTER_BEARER_TOKEN` — X API v2
- `N8N_WEBHOOK_URL` — optional, for automated n8n publishing

## Constraints

- Each video ≤ 60 seconds
- Exactly one feature per video
- One video per day, daily minimum
