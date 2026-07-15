# Workshop: build a codebase-explainer agent

The complete, runnable code for the hands-on part of the talk :
a **local, private agent** that reads any project folder and explains it —
as plain text or as a styled HTML report. Nothing leaves your machine.

```
workshop/
├── agent.py                     the whole agent (brain + tools + loop)
├── skills/
│   ├── summarize-codebase.md    strategy 1: plain-text explanation
│   └── html-report.md           strategy 2: styled HTML report in /tmp/
└── sample-project/              a tiny Flask to-do app to practice on
```

## Setup (once, ~5 minutes)

1. **Install a local model runtime** — either:
   - [Ollama](https://ollama.com) (CLI): `curl -fsSL https://ollama.com/install.sh | sh`
   - [LM Studio](https://lmstudio.ai) (GUI): install, then enable
     *Developer → Local Server* and change `base_url` in `agent.py` to
     `http://localhost:1234/v1`.
2. **Pull a small _tool-capable_ model** (not every model can call tools —
   check for the `tools` tag on ollama.com):
   ```
   ollama pull nemotron-3-nano:4b
   ```
3. **Install the client library:**
   ```
   pip install openai
   ```
   (Only the client — it talks to `localhost`, not to the cloud.)

## Run it

```
# Plain-text explanation (triggers skills/summarize-codebase.md)
python agent.py sample-project

# Styled HTML report (triggers skills/html-report.md)
python agent.py sample-project "Explain this project as a beautiful HTML page."
# -> open file:///tmp/sample-project.html
```

Then point it at one of **your own** repos:

```
python agent.py ~/code/my-repo "What does this project do?"
```

The tool calls the model makes are printed to stderr as they happen, so you
can watch the think → act → observe loop live.

## When it misbehaves

| Symptom | Fix |
|---|---|
| `400: model does not support tools` or never calls a tool | Model isn't tool-capable: `ollama pull qwen2.5` (or `llama3.1`) and change `MODEL` in `agent.py` |
| Garbled / invalid JSON arguments | Keep `temperature=0` (already set); try a bigger model |
| Loops forever / re-reads files | `MAX_STEPS` caps it at 15 — lower it if you like |
| `connection refused` | Start the server: `ollama serve` (port 11434) or LM Studio's Local Server toggle |
| Ignores the skill | Sharpen the trigger words in the skill's `description` |

## Extend it (good first exercises)

- Auto-open the report: `import webbrowser; webbrowser.open(...)`.
- Add a `search_code(pattern)` tool (keep it read-only).
- Add a new behavior with **zero code changes**: drop a
  `skills/review-code.md` with its own trigger description.
- Let it write *into* the repo — but only behind a confirmation prompt
  (that's a **hook**, your guardrail, not the model's choice).
