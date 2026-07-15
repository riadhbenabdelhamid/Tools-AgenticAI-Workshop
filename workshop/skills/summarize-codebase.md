---
name: summarize-codebase
description: Explain what a project does, as plain text in the chat.
  Use when the user asks what a directory, repo, or codebase does.
  NOT for HTML pages or styled reports -- use html-report for those.
---
# Summarize a codebase
  1. list_dir(path) to see the layout.
  2. read_file the high-signal files FIRST: README, the entry point
     (main.py / index.js / app.*), and config (pyproject / package.json).
  3. Skim a few more files only if needed -- don't read everything.
  4. Answer: Purpose, Key components, How to run, Dependencies.
