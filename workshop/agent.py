#!/usr/bin/env python3
"""The codebase-explainer agent from the workshop (module 06e), complete.

A local, private agent: a small model served by Ollama / LM Studio, three
tools (two read-only + one write sandboxed to /tmp), and Markdown skills
whose descriptions act as triggers (progressive disclosure).

Usage:
    python agent.py [path] ["question"]

    python agent.py sample-project
    python agent.py ~/my/repo "Explain this project as a beautiful HTML page."

Requires: pip install openai   (the client only; nothing goes to the cloud)
"""

import json
import sys
from pathlib import Path

from openai import OpenAI

# --- The brain: a local model behind an OpenAI-compatible endpoint --------
MODEL = "nemotron-3-nano:4b"  # must be tool-capable; "qwen2.5" / "llama3.1" also work
client = OpenAI(
    base_url="http://localhost:11434/v1",  # Ollama; LM Studio: :1234/v1
    api_key="local",                       # any string; ignored locally
)

MAX_STEPS = 15  # stopping condition: never loop forever

# --- The hands: three tools + the skill loader -----------------------------
SKIP = {".git", "node_modules", "__pycache__", ".venv", "venv"}
SKILLS = Path(__file__).parent / "skills"


def list_dir(path="."):
    """List files under a directory (capped, noise filtered)."""
    files = [str(p) for p in Path(path).rglob("*")
             if p.is_file() and not (SKIP & set(p.parts))]
    return "\n".join(files[:200]) or "(empty)"


def read_file(path):
    """Read one file, truncated to protect the context window."""
    return Path(path).read_text(errors="ignore")[:2000]


def write_report(name, html):
    """The ONE write the agent has -- and only ever under /tmp/."""
    out = Path("/tmp") / Path(name).name  # Path(...).name strips any dirs
    if not out.suffix:
        out = out.with_suffix(".html")    # models sometimes drop the extension
    if "\\n" in html and "\n" not in html:
        html = html.replace("\\n", "\n")  # small models double-escape JSON
    out.write_text(html)
    return f"wrote {out}"


def load_skill(name):
    """Fetch a skill's full body (its playbook) on demand."""
    return (SKILLS / f"{name}.md").read_text()


def skill_menu():
    """Only the frontmatter (name + trigger description) of every skill."""
    return "\n".join(f.read_text().split("---")[1].strip()
                     for f in sorted(SKILLS.glob("*.md")))


# --- The menu: what the model sees (JSON Schema per tool) ------------------
def tool(name, desc, props, required):
    return {"type": "function", "function": {
        "name": name, "description": desc,
        "parameters": {"type": "object", "properties": props,
                       "required": required}}}


TOOLS = [
    tool("list_dir", "List files under a directory. Use FIRST to see the layout.",
         {"path": {"type": "string", "description": "Directory, default '.'"}}, []),
    tool("read_file", "Read one file's text. Use to inspect a specific file.",
         {"path": {"type": "string", "description": "Path to the file"}}, ["path"]),
    tool("write_report", "Save an HTML report under /tmp/ and return its path.",
         {"name": {"type": "string"}, "html": {"type": "string"}},
         ["name", "html"]),
    tool("load_skill", "Load a saved strategy (skill) by name before acting.",
         {"name": {"type": "string", "description": "Skill name from the list"}},
         ["name"]),
]
DISPATCH = {"list_dir": list_dir, "read_file": read_file,
            "write_report": write_report, "load_skill": load_skill}


# --- The loop: think -> act -> observe, until done --------------------------
def run(target, question):
    system = ("You explain codebases using the given tools. "
              "If a saved strategy fits the request, call load_skill(name) "
              "first and follow it.\nAvailable strategies:\n" + skill_menu())
    msgs = [{"role": "system", "content": system},
            {"role": "user", "content": f"Project directory: {target}\n{question}"}]

    for _ in range(MAX_STEPS):
        reply = client.chat.completions.create(
            model=MODEL, tools=TOOLS, messages=msgs,
            temperature=0,  # cold sampling: reliable tool calls (module 01a)
        ).choices[0].message
        msgs.append(reply)
        if not reply.tool_calls:            # no tool call -> final answer
            print(reply.content or "(the model sent no final message)")
            return
        for c in reply.tool_calls:          # act, then observe
            args = json.loads(c.function.arguments or "{}")
            print(f"  -> {c.function.name}({args})", file=sys.stderr)
            try:                            # feed errors back: it self-corrects
                if c.function.name not in DISPATCH:
                    raise NameError(f"'{c.function.name}' is not a tool. "
                                    "Strategies are loaded with load_skill(name).")
                out = DISPATCH[c.function.name](**args)
            except Exception as e:
                out = f"ERROR: {e}"
            msgs.append({"role": "tool", "tool_call_id": c.id, "content": out})
    print("Stopped: hit the step limit without a final answer.", file=sys.stderr)


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "."
    question = sys.argv[2] if len(sys.argv) > 2 else "What does this project do?"
    run(target, question)
