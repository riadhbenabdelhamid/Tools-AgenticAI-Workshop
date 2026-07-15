---
name: html-report
description: Produce a polished, self-contained HTML report of what the
  code does and save it under /tmp/. ALWAYS use this one when the user
  mentions HTML, a web page, a report, or a "nice" / "beautiful" page.
---
# HTML report
  1. Gather the facts first (the summarize-codebase steps, or list/read).
  2. Build ONE self-contained .html: a <style> block (system font,
     centered card with a subtle shadow, readable <pre>), then sections
     for Purpose / Key components / How to run / Dependencies.
  3. write_report("<project>.html", html)   # lands in /tmp/
  4. Reply with the path: /tmp/<project>.html
