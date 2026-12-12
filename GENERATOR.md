# Profile README generator

Everything under `assets/` and `telemetry/` is generated. Edit the inputs, rebuild, and preview.

## Layout

| Path | Purpose |
| --- | --- |
| `README.md` | The profile page, **generated** by `generator/readme.py` on every build (do not hand-edit). Real Markdown headings, text links and a project list; SVGs are figures with full `alt` text. |
| `generator/tokens.py` | Palette, radii, grid. Blue means implemented or measured; violet means memory state, planned or conceptual. |
| `generator/content.py` | All copy, links and project facts, each with its source noted. The only file to edit for content changes. |
| `generator/svgtext.py` | HarfBuzz shaping and glyph outlining. Each glyph is stored once per file and placed with `<use>`. |
| `generator/kit.py` | Document wrapper, die-frame panels, textures, `Timeline` (seconds to keyTimes), typing helper, image embedding. |
| `generator/components/*.py` | One module per artwork. Docstrings describe each choreography. |
| `generator/telemetry.py` | Fetches public GitHub data into `data/telemetry.json` (no token needed). |
| `generator/fonts/` | Sora, IBM Plex Sans and IBM Plex Mono, with their OFL licenses in `fonts/licenses/`. |
| `generator/media/` | The genuine AetherTrace and LuminaryRenderer renders, downscaled and embedded at build time. |
| `.github/workflows/profile-telemetry.yml` | Twice-daily telemetry refresh from public data; `contents: write` is its only permission. |

## Commands

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r generator\requirements.txt
.venv\Scripts\python generator\telemetry.py sanjog1000     # refresh data/telemetry.json
.venv\Scripts\python generator\build.py                    # rebuild every SVG and README.md
.venv\Scripts\python generator\build.py hero gemm          # rebuild selected modules or project keys ("projects" = all project cards)
```

## Common updates

- **Projects are one registry**: `PROJECTS` in `content.py`. Each entry sets `tier` (`featured` = its own animated component, `additional` = the shared compact card in `components/project_card.py`), `order`, `visible`, `verified` and, for featured ones, `component` and `layout` (`full` or `half`; consecutive halves pair up). `PROJECT_LIMITS` caps each tier so the README cannot grow without bound; anything beyond the cap is reached through the **All repositories** link. Card numbers, README order, bullets, links and alt text are all derived, and artwork of hidden or removed projects is deleted on build.
  - *Add*: copy the `aethercore` entry, fill every field from the published repository, set `verified` and `visible` to `True`, rebuild.
  - *Reorder*: change `order`. *Hide*: `visible: False`.
  - *Promote*: write `components/<name>.py` with a `build()` that returns the SVG, set `tier: "featured"` and `component`. *Demote*: set `tier: "additional"` and give it `metrics` (value, label) and `tags`.
- **AetherCore** is prepared but hidden (`visible: False`, `verified: False`). A visible entry that is not verified or has no repository stops the build.
- **Project status changes**: edit the entry (`status`, `built` / `ongoing` / `planned`, `ladder`, `metrics`, `summary`) and rebuild; README text and alt text follow automatically.
- **New benchmark numbers**: change `metrics` in `content.py` and cite the source in the comment beside it. Never type a number that is not in a repository README or result file.
- **New taglines**: edit `TAGLINES`. Keep each under about 40 characters; the hero schedule, launch routes and occupancy trace are recomputed.
- **New article**: add it to `WRITING` (the README Writing line is generated), and to a project's `article` field if it belongs to one.
- **Palette or type**: edit `tokens.py` or the font roles at the bottom of `svgtext.py`. `text()` raises an error if a font lacks a character.

## Rules the generator follows

1. Self-contained SVG: no scripts, web fonts or external requests at view time.
2. Every SMIL-animated component has a complete still frame in `<g class="st">`, swapped in by `prefers-reduced-motion`; CSS-animated parts use their final state as the base style.
3. Timelines are authored in seconds and compiled to keyTimes, so changing text or durations keeps motion in sync.
4. Illustrations that are not literal (the die floorplan, HopperKV dataflow, Luminary grain) are labelled conceptual or illustrative inside the artwork.
