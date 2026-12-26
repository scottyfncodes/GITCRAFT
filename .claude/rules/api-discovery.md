---
paths:
  - "apidiscovery/**"
  - "studio/server.py"
  - "scripts/mcp.sh"
  - "forgecraft/ui_server.py"
  - ".github/workflows/api-catalog.yml"
---

# API Discovery

- `tests/test_api_discovery.py` must pass after any change under `apidiscovery/`, its tools in `studio/server.py`, its sandbox grant in `scripts/mcp.sh`,
  `forgecraft/ui_server._publish_apis` or `.github/workflows/api-catalog.yml`. API Discovery never states pricing, limits, reliability or licence
  terms as facts and never shows a numeric score; a link check is "answered on this date", never reliability, and a refusal is never "down"; a failed
  or implausible upstream fetch never replaces the working catalogue, and a missing catalogue never fails a tool or the site build; generated guidance
  keeps credentials in server-side environment variables (never client code, never a client-exposed name), states no endpoint the catalogue does
  not have, and lets catalogue text reach code only as letters, digits and `. _ -`; it reads projects read-only and never reads secret files; the page's
  search, statements and guides stay identical to the Python ones (the parity checks). It is never a department: no manifest, rubric, finding, P0/P1,
  score or readiness effect, and it never changes the scoring-integrity rules.
