#!/usr/bin/env python3
"""
Java/Spring Boot Daily Short Video Generator
Usage:
  python generator.py generate              # Generate next video script
  python generator.py generate --render     # Generate + output render JSON
  python generator.py generate --capture    # Generate + code screenshot HTML
  python generator.py generate --render --capture  # All outputs
  python generator.py status                # Show topic statuses
  python generator.py add "title" --category java8 --difficulty beginner
  python generator.py done <topic-id>       # Mark topic published
"""

import json
import os
import random
import subprocess
import sys
import tempfile
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).parent


def load_json(path: Path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ── Topic CRUD ──────────────────────────────────────────────────────────────


def load_all_topics():
    config = load_json(ROOT / "config.json")
    topics = []
    for filename in config["topic_files"]:
        path = ROOT / "topics" / filename
        if path.exists():
            for t in load_json(path):
                t["_source"] = filename
                topics.append(t)
    return topics


def save_topic(topic_id: str, updates: dict):
    for filename in os.listdir(ROOT / "topics"):
        if not filename.endswith(".json"):
            continue
        path = ROOT / "topics" / filename
        data = load_json(path)
        for t in data:
            if t["id"] == topic_id:
                t.update(updates)
                save_json(path, data)
                return True
    return False


def add_topic(title: str, category: str, difficulty: str, hook_style: str = "", code_snippet: str = "", tags: list = None):
    config = load_json(ROOT / "config.json")
    filename = f"{category}.json"
    if filename not in config["topic_files"]:
        config["topic_files"].append(filename)
        save_json(ROOT / "config.json", config)

    path = ROOT / "topics" / filename
    data = load_json(path) if path.exists() else []

    prefix_map = {"java8": "j8", "springboot3": "sb3", "microservices": "ms"}
    prefix = prefix_map.get(category, category[:3])
    existing_ids = {t["id"] for t in data}
    n = 1
    while f"{prefix}-{n:03d}" in existing_ids:
        n += 1
    topic_id = f"{prefix}-{n:03d}"

    entry = {
        "id": topic_id,
        "title": title,
        "category": category,
        "difficulty": difficulty or "beginner",
        "hook_style": hook_style or "curiosity",
        "code_snippet": code_snippet or "",
        "status": "pending",
        "tags": tags or [category],
    }
    data.append(entry)
    save_json(path, data)
    print(f"Added {topic_id}: {title}")


# ── Script Generation ───────────────────────────────────────────────────────


def pick_hook(hook_style: str, topic: dict) -> str:
    hooks = load_json(ROOT / "hooks" / "hooks.json")
    style = hooks["hook_styles"].get(hook_style, hooks["hook_styles"]["curiosity"])
    template = random.choice(style["templates"])
    title = topic.get("title", "")
    feature_short = title.split(":")[0].strip() if ":" in title else title.split(" in ")[0].strip()
    fills = {
        "anti_pattern": topic.get("anti_pattern", "that old way"),
        "bad_habit": topic.get("bad_habit", "unnecessary code"),
        "benefit": topic.get("benefit", "code quality"),
        "metric": topic.get("metric", "code quality"),
        "mistake": topic.get("mistake", "this pattern"),
        "lines_of_code": topic.get("lines_of_code", "10 lines"),
        "few_lines": topic.get("few_lines", "1 line"),
        "percentage": topic.get("percentage", "50"),
        "bad_state": topic.get("bad_state", "messy code"),
        "good_state": topic.get("good_state", "clean code"),
        "old_approach": topic.get("old_approach", "the old way"),
        "new_approach": topic.get("new_approach", "the new way"),
        "result": topic.get("result", "better code"),
        "feature": feature_short,
        "framework": topic.get("framework", "Java"),
        "framework_version": topic.get("framework_version", "Java 8"),
        "task": topic.get("task", "write code"),
        "lines_saved": topic.get("lines_saved", "5 lines"),
        "time": topic.get("time", "hours"),
        "category": topic.get("category", "Java"),
        "bad_outcome": topic.get("bad_outcome", "performance"),
        "context": topic.get("context", "production"),
    }
    for k, v in fills.items():
        template = template.replace("{" + k + "}", str(v))
    return template


def build_script(topic: dict) -> dict:
    """Generate a full 60-second script from a topic."""
    hooks = load_json(ROOT / "hooks" / "hooks.json")
    config = load_json(ROOT / "config.json")

    hook_style = topic.get("hook_style", "curiosity")
    hook_line = pick_hook(hook_style, topic)
    cta_template = hooks["hook_styles"][hook_style]["cta"]
    cta = cta_template.format(
        category=topic.get("category", "Java"),
        feature=topic.get("title", "this feature"),
        framework=topic.get("framework", "Java"),
    )

    title = topic["title"]
    code = topic.get("code_snippet", "")
    lines = code.strip().split("\n")
    # Split code into problem vs solution parts
    split_marker = None
    for i, line in enumerate(lines):
        if line.strip().startswith("//") and ("After" in line or "New" in line or "Clean" in line or "// " in line.strip()[3:]):
            split_marker = i
            break
    if split_marker and split_marker > 1:
        problem_code = "\n".join(lines[:split_marker])
        solution_code = "\n".join(lines[split_marker:])
    else:
        mid = len(lines) // 2
        problem_code = "\n".join(lines[:mid])
        solution_code = "\n".join(lines[mid:])

    feature_short = title.split(":")[0] if ":" in title else title.split(" in ")[0]
    voiceover_parts = [
        f"{hook_line}",
        f"Most developers do it the hard way. Look at this code. {topic.get('problem_summary', 'It works, but it is verbose and error-prone.')}",
        f"Here is the fix. {topic.get('solution_summary', 'This is cleaner, safer, and more readable.')} Let me walk you through it.",
        f"Pro tip: {topic.get('pro_tip', 'Use this pattern everywhere you can. It makes your code more maintainable.')}",
        cta,
    ]

    return {
        "topic_id": topic["id"],
        "title": title,
        "category": topic["category"],
        "difficulty": topic["difficulty"],
        "hashtags": config.get("hashtags", []),
        "acts": {
            "hook": {
                "duration": "0-3s",
                "text": hook_line,
                "on_screen": hook_line,
                "voiceover": voiceover_parts[0],
            },
            "problem": {
                "duration": "3-15s",
                "text": topic.get("problem_summary", "Common mistake in legacy code"),
                "code": problem_code,
                "voiceover": voiceover_parts[1],
            },
            "solution": {
                "duration": "15-45s",
                "text": topic.get("solution_summary", "Clean solution"),
                "code": solution_code,
                "voiceover": voiceover_parts[2],
            },
            "pro_tip_cta": {
                "duration": "45-60s",
                "text": topic.get("pro_tip", f"Use {feature_short} in your daily work."),
                "cta": cta,
                "voiceover": f"{voiceover_parts[3]} {voiceover_parts[4]}",
            },
        },
        "full_voiceover": ". ".join(voiceover_parts),
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


# ── Render JSON Output ──────────────────────────────────────────────────────


def build_render_json(script: dict, topic: dict) -> dict:
    config = load_json(ROOT / "config.json")

    acts = script["acts"]
    code = topic.get("code_snippet", "")
    lines = code.strip().split("\n")
    split_at = len(lines) // 2
    problem_code = "\n".join(lines[:split_at])
    solution_code = "\n".join(lines[split_at:])

    voice = config.get("voiceover_voice", "en-US-Neural2-D")

    return {
        "render_api": config.get("render_api", "json2video"),
        "payload": {
            "resolution": "1080x1920",
            "fps": 30,
            "format": "mp4",
            "background_color": "#0D1117",
            "scenes": [
                {
                    "id": "hook",
                    "duration": 3,
                    "elements": [
                        {"type": "text", "content": acts["hook"]["text"], "font_size": 64, "color": "#FFFFFF", "position": "center", "bold": True},
                        {"type": "text", "content": topic["title"], "font_size": 32, "color": "#58A6FF", "position": "bottom"}
                    ]
                },
                {
                    "id": "problem",
                    "duration": 12,
                    "elements": [
                        {"type": "code", "content": problem_code, "language": "java", "font_size": 28, "line_numbers": True},
                        {"type": "text", "content": "Avoid", "position": "top_right", "color": "#FF4444", "font_size": 36}
                    ]
                },
                {
                    "id": "solution",
                    "duration": 30,
                    "elements": [
                        {"type": "code", "content": solution_code, "language": "java", "font_size": 28, "line_numbers": True},
                        {"type": "text", "content": "Do This", "position": "top_right", "color": "#00FF88", "font_size": 36}
                    ]
                },
                {
                    "id": "pro_tip",
                    "duration": 10,
                    "elements": [
                        {"type": "text", "content": "Pro Tip", "font_size": 48, "color": "#FFA500", "position": "top"},
                        {"type": "text", "content": acts["pro_tip_cta"]["text"], "font_size": 36, "color": "#FFFFFF", "position": "center"}
                    ]
                },
                {
                    "id": "cta",
                    "duration": 5,
                    "elements": [
                        {"type": "text", "content": "Follow for daily Java tips", "font_size": 40, "color": "#58A6FF", "position": "center"},
                        {"type": "text", "content": acts["pro_tip_cta"]["cta"], "font_size": 32, "color": "#FFFFFF", "position": "bottom"}
                    ]
                }
            ],
            "audio": {
                "voiceover": {
                    "type": "tts",
                    "voice": voice,
                    "text": script["full_voiceover"]
                }
            },
            "subtitles": {
                "enabled": True,
                "language": "en"
            }
        }
    }


# ── Code Capture (Carbon API) ──────────────────────────────────────────────


def capture_code(code: str, out_path: Path, language: str = "java"):
    """Render code snippet as a standalone HTML page (opens like a code screenshot)."""
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/github-dark.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/languages/java.min.js"></script>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    background: #0D1117;
    display: flex; justify-content: center; align-items: center;
    min-height: 100vh; font-family: 'JetBrains Mono', monospace;
  }}
  .code-card {{
    background: #161B22; border-radius: 12px; padding: 32px;
    margin: 40px; width: auto; max-width: 1080px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.4);
    border: 1px solid #30363D;
  }}
  .code-card .window-dots {{
    display: flex; gap: 8px; margin-bottom: 24px; padding-left: 4px;
  }}
  .code-card .window-dots span {{
    width: 12px; height: 12px; border-radius: 50%;
    display: inline-block;
  }}
  .code-card .window-dots .r {{ background: #FF5F56; }}
  .code-card .window-dots .y {{ background: #FFBD2E; }}
  .code-card .window-dots .g {{ background: #27C93F; }}
  pre {{ margin: 0; padding: 0; background: transparent !important; }}
  code {{
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 16px !important; line-height: 1.6 !important;
    background: transparent !important; padding: 0 !important;
  }}
  .hljs {{ background: transparent !important; }}
</style>
</head>
<body>
<div class="code-card">
  <div class="window-dots"><span class="r"></span><span class="y"></span><span class="g"></span></div>
  <pre><code class="language-{language}">{code.rstrip()}</code></pre>
</div>
<script>hljs.highlightAll();</script>
</body>
</html>"""
    out_path.write_text(html, encoding="utf-8")
    print(f"  Code page: {out_path}")
    print(f"  (Open in browser and screenshot for X/LinkedIn posts)")
    return True


# ── CLI Commands ────────────────────────────────────────────────────────────


def cmd_generate(render: bool = False, capture: bool = False):
    topics = load_all_topics()
    pending = [t for t in topics if t["status"] == "pending"]
    if not pending:
        print("No pending topics. Add more with `add` command.")
        return

    topic = pending[0]
    print(f"Selected: {topic['id']} — {topic['title']}")

    script = build_script(topic)
    out_dir = ROOT / "media"
    out_dir.mkdir(exist_ok=True)
    date_str = datetime.now(timezone.utc).strftime("%Y%m%d")
    script_path = out_dir / f"{date_str}-{topic['id']}-script.json"
    save_json(script_path, script)
    print(f"Script saved: {script_path}")

    save_topic(topic["id"], {"status": "scripted"})
    print(f"Topic {topic['id']} → status: scripted")

    if capture:
        code = topic.get("code_snippet", "")
        if code.strip():
            html_path = out_dir / f"{date_str}-{topic['id']}-code.html"
            capture_code(code, html_path)
        else:
            print("  No code_snippet to capture for this topic.")

    if render:
        render_data = build_render_json(script, topic)
        render_path = out_dir / f"{date_str}-{topic['id']}-render.json"
        save_json(render_path, render_data)
        print(f"Render payload saved: {render_path}")
        print("\n--- Render JSON (send to API) ---")
        print(json.dumps(render_data, indent=2))

    print(f"\nToday's script - {topic['title']}")
    print(f"  Hook: {script['acts']['hook']['text']}")
    print(f"  CTA:  {script['acts']['pro_tip_cta']['cta']}")
    print(f"  Voiceover: {script['full_voiceover'][:120]}...")


def cmd_status():
    topics = load_all_topics()
    by_status = {}
    for t in topics:
        by_status.setdefault(t["status"], []).append(t)

    for status in ["pending", "scripted", "recorded", "published"]:
        items = by_status.get(status, [])
        if items:
            print(f"\n{'=' * 50}")
            print(f"{status.upper()} ({len(items)}):")
            print(f"{'=' * 50}")
            for t in items:
                print(f"  {t['id']:12s}  {t['title'][:55]}  [{t['category']}]")
    print()


def cmd_done(topic_id: str):
    if save_topic(topic_id, {"status": "published"}):
        print(f"Marked {topic_id} as published.")
    else:
        print(f"Topic '{topic_id}' not found.")


def cmd_add(title: str, category: str, difficulty: str = "beginner",
            hook_style: str = "", code_snippet: str = "", tags: str = ""):
    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []
    add_topic(title, category, difficulty, hook_style, code_snippet, tag_list)


# ── Entrypoint ──────────────────────────────────────────────────────────────


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    command = sys.argv[1]

    if command == "generate":
        render = "--render" in sys.argv
        capture = "--capture" in sys.argv
        cmd_generate(render, capture)

    elif command == "status":
        cmd_status()

    elif command == "done":
        if len(sys.argv) < 3:
            print("Usage: python generator.py done <topic-id>")
            sys.exit(1)
        cmd_done(sys.argv[2])

    elif command == "add":
        if len(sys.argv) < 3:
            print("Usage: python generator.py add \"title\" --category X [options]")
            sys.exit(1)
        title = sys.argv[2]
        kwargs = {}
        for i in range(3, len(sys.argv), 2):
            if i + 1 < len(sys.argv):
                key = sys.argv[i].lstrip("-")
                kwargs[key] = sys.argv[i + 1]
        cmd_add(title, **kwargs)

    else:
        print(f"Unknown command: {command}")
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
