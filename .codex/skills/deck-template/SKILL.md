---
name: deck-template
description: Register and reuse presentation (PPT) templates for seminar decks. Use when the user wants to register a .pptx/.potx as a named style (e.g. "yonsei"), list or inspect registered styles, or build a seminar slide deck and presenter script from a paper/project folder using a registered style with python-pptx.
---

# Deck Template

## Overview

Two jobs:

1. **Register a style.** Copy a `.pptx`/`.potx` into this skill under a short name, record its layouts, and write a
   style memo so later decks look the same.
2. **Build a deck with a style.** Generate `build/build_deck.py` with the bundled `pptlib.py` helpers on the
   registered template, render-check it, and write the presenter script `script.md`.

Registered styles live in `references/templates/<name>/` and are listed in `references/registry.json`.
Both are git-ignored: templates are registered per machine and are not published with this repo, so a fresh
clone starts with no styles. The default style is **yonsei** when it is registered locally.

## Register a style

Input gate: the user must give a `.pptx`/`.potx` path and a short name (lowercase, digits, hyphen). If the name is
missing, propose one from the file name and confirm.

```bash
python3 scripts/register_template.py register <name> <file.pptx> \
    [--notes "one line"] [--pptlib helper.py] [--preview thumbs.jpg] [--force]
```

- The script copies the file to `references/templates/<name>/template.pptx`, writes `layouts.md` (slide size,
  masters, layout names; needs python-pptx — run via `uv run --with python-pptx --with lxml python ...` when
  python-pptx is not installed) and a `style.md` stub, and updates `registry.json`.
- Then **fill `style.md` by hand**: open the template (or render thumbnails with
  `soffice --headless --convert-to pdf` + `pdftoppm -jpeg -r 40`), decide which layouts serve as cover / body /
  emphasis, note fonts, main colors, header and footer conventions, the usable body area in inches, and things
  to avoid. Use the `style.md` of an already registered style as the model when there is one.
- If the template has no helper module, copy the `pptlib.py` of an already registered style next to it and adjust
  the constants (fonts, colors, `header()` geometry) to the new template. Keep square-corner shapes unless the
  template clearly uses rounded ones.
- Report: name, file path, layouts found, what `style.md` still lacks.

List / inspect:

```bash
python3 scripts/register_template.py list
python3 scripts/register_template.py show <name>
```

## Build a deck with a style

Follow `references/deck-workflow.md` step by step. Short form:

1. Pick the style (`yonsei` unless told otherwise; if it is not registered, ask which style to use or for a
   `.pptx` to register) and read its `style.md` and `layouts.md`.
2. In the target folder create `build/`, copy the style's `pptlib.py` (do not edit it), and write
   `build/build_deck.py` starting from `references/templates/<name>/example_build_deck.py`.
   `TEMPLATE` must point at the registered `template.pptx` inside this skill (absolute path), not a copy.
3. Run `uv run --with python-pptx --with lxml python build_deck.py` from `build/`.
4. Render-check: convert to PDF with `soffice`, thumbnail with `pdftoppm`, look at every slide, fix overflow and
   overlaps, rebuild. Repeat at least twice. This step is not optional when `soffice` exists.
5. Write `script.md` whose slide numbers and titles match the deck exactly; explain terms inline, read the
   numbers in tables aloud, presenter voice only.
6. Verify slide count = script sections, all picture paths exist, no temp files left.

When the deck is for a paper prepared by `paper-seminar`, take facts, page numbers and figures from
`seminar.md` and `figures/`; do not re-derive them.

## Do not

- Write into template placeholders (strip them; draw title/body yourself).
- Copy the 4MB template into every seminar folder.
- Use rounded rectangles, shadows or gradients on the yonsei style.
- Report completion without the render check (or without saying it was skipped and why).
