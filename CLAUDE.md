# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Font merging tool that combines Chinese and English fonts. Takes a Chinese base font and merges English monospace font glyphs into it, replacing ASCII characters with the English font's glyphs for better code display. Pure Python CLI, no build step, no test suite.

## Commands

Run all commands from the repo root (config/manifest/output paths are relative to CWD).

```bash
python main.py download                     # Download all fonts to cache
python main.py download FiraCode            # Download specific fonts (exact name match)
python main.py build                        # Build all combinations (incremental)
python main.py build --profile dev          # Build profile (profile chinese x english)
python main.py build LXGWWenKai+FiraCode    # Build specific combination(s)
python main.py build --force                # Ignore manifest, rebuild everything
python main.py install                      # Install all outputs to system
python main.py install LXGWWenKai+FiraCode  # Install matching outputs (substring match)
python main.py uninstall                    # Uninstall from system
python main.py clean                        # Clean output directory (prompts; --force skips)
python main.py list                         # List fonts, profiles, output count (--verbose)
```

Notes:
- Specific combinations must use the `Chinese+English` form. Passing two separate names (`build LXGWWenKai FiraCode`) does not work — each positional arg is resolved independently and must match both a Chinese and an English name.
- `build` reuses source paths recorded in `fonts/manifest.json`; only if none exist does it trigger a full `download` first. If some sources are missing, those combinations are skipped with "source font not found".
- There is no lint or test command. Verify changes by running `python main.py build --profile dev` and inspecting `fonts/output/`.

Output: `fonts/output/{Chinese}+{English}.otf`. Cache: `fonts/cache/`. Manifest: `fonts/manifest.json`.

## Configuration

Edit `pyproject.toml` `[tool.font-merge]` section (read by `config.py` with `tomllib`):

- `chinese-fonts`: Base Chinese fonts
- `english-fonts`: English monospace fonts to merge
- `output-dir` / `cache-dir`: default `fonts/output` / `fonts/cache`
- `profiles.<name>`: `chinese` / `english` lists; omitting either means "all configured fonts" (`full` relies on this)

Each font entry supports `name` (output identifier), `github`, `download` (URL or local path; ZIP, 7z, or TTF/OTF), `stars`, `index` (TTC face index — parsed into `FontSource` but `merger.py` currently always uses face 0).

**Important:** Do NOT modify the font source lists (chinese-fonts, english-fonts) in pyproject.toml unless explicitly requested. Profiles can be customized for different build scopes.

## Architecture

Modular Python project with manifest-driven incremental builds:

- `main.py` — CLI entry point (`argparse` subcommands), orchestrates phases
- `config.py` — Loads `pyproject.toml` into `Config`/`FontSource`/`Profile` dataclasses
- `manifest.py` — `Manifest` dataclass persisted as JSON; tracks source mtime/size and per-combination output state
- `downloader.py` — Phase 1: download + extract fonts into `fonts/cache/`
- `merger.py` — Phase 2: merge fonts in a `ProcessPoolExecutor` (one worker per CPU)
- `installer.py` — Phase 3/4: install/uninstall/clean (Windows-only, see below)

### Merge algorithm (`merger.py:merge_single`)

For each `(zh, en)` pair:
1. Detect CFF (`CFF ` table) on either font; if present, try `pyftsubset --format=ttf` conversion (needs `pyftsubset` on PATH). If conversion fails it falls back to the original and only cmap remapping happens — fonttools cannot copy CFF glyphs between fonts. This is a known limitation.
2. Save both fonts to temp files and reopen lazily (workaround for lazy-loading state), delete `vhea`/`vmtx`/`VDMX` vertical metric tables from the base.
3. Copy the English font's `hmtx` metrics into the base for every English glyph name.
4. TTF path: deep-copy `glyf` glyphs for ASCII (`cp < 0x100`) glyphs that do not already exist in the base, then remap cmap entries `< 0x100` to the English glyph names (only when that glyph exists in the base). CFF / TTC paths skip glyph copying and only remap cmap entries whose glyph name already exists in the base.
5. Rename `name` table IDs 1 and 4 to `{zh}+{en}` / `{zh}+{en} Regular`, save to `output_dir/{zh}+{en}.otf` (extension is always `.otf`; actual outline format follows the base font).

### Download & cache (`downloader.py`)

- `get_font_name_from_url()` maps URLs back to configured font names via hardcoded `name_map` heuristics (GitHub URL patterns, archive filename, `fonts.gstatic.com`). Adding a new font whose URL doesn't match an existing key requires adding it to these maps.
- Downloads go to `fonts/cache/<archive filename>`; archives are extracted once into a sibling directory (`fonts/cache/<name-without-ext>/`). Google Fonts URLs are stored as `<name>.ttf`.
- `find_font_in_cache()` / `find_font_file()` pick a face with priority: filename containing `regular` / `-r.` > `normal` > best fuzzy match by name-length ratio (threshold 0.3 for substring matches).
- httpx downloads retry up to 3 times with a browser User-Agent.

### Incremental builds (`manifest.py`)

`fonts/manifest.json` (committed to git) stores `sources` (path/mtime/size per font name) and `outputs` (path/dirty/status per `zh+en`). `merge()` skips a combination only when the output file exists and neither source reports changed. Caveat: `check_source_changed()` compares `source.size != info[0]` (mtime) instead of size, so in practice sources are nearly always reported as changed and combinations rebuild unless `manifest` is `None`. `manifest` is written back after `download` and `build`.

### Installer (`installer.py`)

Windows-only: copies output fonts to `%LOCALAPPDATA%\Microsoft\Windows\Fonts` and registers them under `HKCU:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts` via PowerShell `Set-ItemProperty`. Uninstall removes the registry value and file; `clean` only deletes files in `output_dir`.

## Dependencies

- Python 3.14+
- fonttools (TTFont manipulation; `pyftsubset` CLI used for CFF conversion)
- httpx (font downloads)
- py7zr (7z extraction)

## Repository Hygiene

- Test output files (`.ttf`, `.cff`) in the repo root are from development — do not commit these to version control (`test.cff` is currently tracked and should not be added to).
- `README.md` is outdated (references `font_merge.py`, `output/`, `cache/`, and removed fonts) — trust `main.py`, `pyproject.toml`, and this file instead.
- `AGENTS.md` is a Codex copy of this file; keep the shared content in sync when updating one.

---

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:

- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:

- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:

- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:

- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:

```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.
