# AGENTS.md

<!-- CODEGRAPH_START -->
## CodeGraph

Before doing anything, consult CodeGraph first to understand or locate code. The
`.codegraph/` directory exists at the repo root and stays in sync automatically.

- **MCP tool** (when available): `codegraph_codegraph_explore` answers most code
  questions in one call — the relevant symbols' verbatim source plus the call
  paths between them, including dynamic-dispatch hops grep can't follow. Name a
  file or symbol in the query to read its current line-numbered source. If it's
  listed but deferred, load it by name via tool search.
- **Shell** (always works): `codegraph explore "<symbol names or question>"`
  prints the same output.

Reach for it BEFORE grep/find or reading files. If there is no `.codegraph/`
directory, skip CodeGraph entirely — indexing is the user's decision.

OpenCode puts the MCP server's key in front of each tool's name, so it lists
this tool as `codegraph_codegraph_explore` where other agents list
`codegraph_explore`; if the server is registered under another key, that key
replaces the first `codegraph_`.
<!-- CODEGRAPH_END -->

## Project

Diagram Maker — a Qt desktop app that builds diagrams visually and exports them
as Mermaid (`.mmd`, `.html`, `.svg`). Thirteen diagram types, all rendered by
Mermaid 12.

## Setup

- Python 3.14 (see `.python-version`), managed with `uv`.
- `uv sync` installs dependencies. The app depends only on PyQt6,
  PyQt6-WebEngine and the standard library.

```bash
uv sync
uv run diagram-maker                        # start the GUI
uv run python -m diagram_maker              # Windows workaround for Smart App Control
uv run diagram-maker my.diagram.json        # open a saved document
uv run diagram-maker --sample usecase       # start from a sample
uv run diagram-maker --export out.mmd       # write mermaid and exit, no GUI
uv run diagram-maker --list                 # list diagram types
```

## Build / test

```bash
uv run python scripts/smoke_test.py     # drives the whole UI offscreen, all types
uv run python scripts/render_check.py   # writes build/render_check.html
uv run python scripts/edge_check.py     # writes build/edge_check.html
```

`smoke_test.py` is the main test: it switches through every diagram type,
exercises add/duplicate/reorder/remove, checks the preview and SVG export, and
round-trips a save/load. It must pass in either preview mode. Run it before
committing generator, spec, or window changes.

`render_check.py` / `edge_check.py` write HTML pages (into `build/`) that render
every sample with real mermaid, to confirm generated syntax stays valid. Serve
`build/` over HTTP before opening them (VS Code refuses `file://` URLs outside a
trusted folder).

## Code layout

```
src/diagram_maker/
    specs.py       one DiagramSpec per diagram type: options, sections, fields
    document.py    DiagramDocument - plain-data document plus samples
    generators.py  document -> mermaid source, with per-row warnings
    preview.py     QtWebEngine preview page, and the browser fallback
    shapes.py      outline icons, drawn for the shape dropdowns
    style.py       the mermaid style statement, read and written as properties
    window.py      the main window, built from the specs
    __init__.py    main() and the headless CLI
```

- `specs.py` is the single source of truth. The property forms in `window.py`
  are generated from it and `generators.py` reads the same definitions, so a
  diagram type is never described twice. Adding a type means adding one
  `DiagramSpec`, one generator function and one sample.
- Mermaid is pinned to `12.0.0` in `preview.py` and `render_check.py` so a new
  mermaid release cannot silently change how existing documents render. Keep
  both pins in step. The `usecase` type needs 12.x (`usecase-beta` keyword).
- `generators.py` writes mermaid source; `window.svgFile()` in `preview.py`
  serialises the SVG as XML (not the string mermaid returns). `smoke_test.py`
  parses that export back with `ElementTree`.

## Conventions

- No code comments unless asked.
- Keep dependencies minimal: the app deliberately avoids data-wrangling/plotting
  libraries. `pyqt6-tools` must never be added (abandoned, hard-pins old PyQt6,
  cannot resolve on 3.12+).
- Windows installer / packaging lives in `scripts/build_installer.py`,
  `packaging/`; PyInstaller arrives via the `packaging` extra.
