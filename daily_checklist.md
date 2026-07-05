# Daily Execution Checklist (30-45 min)

## 1. Generate Script (5 min)
```bash
python generator.py generate
```
- Picks the next pending topic from the list
- Saves script JSON to `media/YYYYMMDD-<id>-script.json`
- Auto-advances topic status: `pending` → `scripted`

## 2. Generate Render Payload (2 min)
```bash
python generator.py generate --render
```
- Outputs JSON for JSON2Video (or Shotstack) API
- Saves to `media/YYYYMMDD-<id>-render.json`

## 3. Record Code Capture (10 min)
- Open the `code_snippet` from the topic
- Screen record: 1080×1920, code editor with dark theme
- Record in 4 segments matching the 4 acts:
  - 3s hook screen
  - 12s problem code
  - 30s solution code
  - 15s pro tip overlay

## 4. Generate Video via API (10 min)
- Post render JSON to JSON2Video or Shotstack API
- Or upload clips to CapCut web editor and assemble
- Add TTS voiceover (handled by API or CapCut)
- Add captions/auto-captions

## 5. Write Post Copy (5 min)
- **LinkedIn**: Problem-solving framing, 3-5 lines, 3 hashtags
- **X/Twitter**: Hook as tweet, code screenshot, 1-2 hashtags
- **YouTube Shorts**: Hook as title, #Shorts + topic tags

## 6. Publish (10 min)
- Upload to YouTube Shorts (manual or via n8n)
- Upload to LinkedIn (native video post)
- Post to X/Twitter (video + code screenshot)
- Mark done: `python generator.py done <topic-id>`

## Weekly Batch (Sunday, 60 min)
- Generate scripts for next 7 days
- Record code captures in bulk
- Schedule renders in API queue
- Pre-write post copy for the week
