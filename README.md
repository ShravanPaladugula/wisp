# Wisp

[![CI](https://github.com/ShravanPaladugula/wisp/actions/workflows/ci.yml/badge.svg)](https://github.com/ShravanPaladugula/wisp/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**Describe it. Watch it print.**

Wisp is a voice-to-3D-print kiosk. Walk up to a touchscreen, say what you want,
watch a 3D model appear and rotate on screen, and walk away with a print-ready
file on a USB stick — or have it sent straight to the printer. No CAD software,
no slicer settings.

*Built at Wizard Hackathon 2026, San Francisco.*

## Two ways to build

**Speak mode — for anything.** Describe an object ("a small dragon holding a
lantern"). Wisp shapes your words into a prompt, generates a mesh with
**Meshy** text-to-3D (or pulls a match from **Printables** / **Thingiverse**),
repairs and scales it to fit the bed, and slices it for the printer.

**Engineer mode — for functional parts.** Ask for a bracket, clip, mount or
pipe clamp. Wisp works out real dimensions, writes parametric **OpenSCAD**
code, renders and slices it, sends it to the printer, and then reviews its own
design for structural problems.

```
Speak mode                              Engineer mode
──────────                              ─────────────
voice / text prompt                     voice / text request
  ↓                                       ↓
Claude: shape the prompt                0  design brief
  ↓                                        graph memory of past builds (FalkorDB)
Meshy text-to-3D                           → miss: live web research (Linkup)
  or Printables / Thingiverse              → Claude sizes the part
  ↓                                     1  Claude writes OpenSCAD
trimesh: repair, fit to bed             2  OpenSCAD renders the STL
  ↓                                     3  OrcaSlicer slices
OrcaSlicer → CuraEngine fallback        4  Moonraker starts the print
  ↓                                     5  Claude reviews the design
USB drive  /  Moonraker
```

Every stage is narrated aloud with **ElevenLabs** (falling back to `espeak`)
and shown live in a **Three.js** viewer — drag to spin, pinch to zoom, toggle
solid / grid / wireframe.

## Quick start

Requires Python 3.12. Slicing needs [OrcaSlicer](https://github.com/OrcaSlicer/OrcaSlicer)
or CuraEngine; Engineer mode also needs [OpenSCAD](https://openscad.org).

```bash
git clone https://github.com/ShravanPaladugula/wisp.git
cd wisp
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt     # Windows: .venv\Scripts\pip

cp .env.example .env                          # then fill in your keys
.venv/bin/uvicorn main:app --port 8000
```

Open <http://localhost:8000> for the landing page, or
<http://localhost:8000/app> for the kiosk itself. Use `localhost` (not an IP)
so the browser allows the microphone.

### Configuration

Everything is configured through `.env`; [.env.example](.env.example) lists
every variable with its default.

| Key | Needed for |
|-----|-----------|
| `MESHY_API_KEY` | **Required.** Text-to-3D generation |
| `ANTHROPIC_API_KEY` | Engineer mode, prompt shaping, design review |
| `ELEVENLABS_API_KEY` | Natural voice (otherwise `espeak` / macOS `say`) |
| `PRINTER_IP` / `MOONRAKER_URL` | Printing over the network to a Klipper printer |
| `THINGIVERSE_APP_TOKEN` | Thingiverse search (Printables needs no key) |
| `FALKORDB_*` | Graph memory of past Engineer builds |
| `LINKUP_API_KEY` | Live web research for part dimensions |
| `SUPABASE_*`, `INSFORGE_*` | Cloud backup of models and events |
| `LASER_*`, `GUILD_*`, `ROCKETRIDE_*` | Telemetry, audit log, alternate brief pipeline |

Every optional integration is lazily loaded and skipped when unconfigured, so
the kiosk boots with just a Meshy key. `GET /api/health` reports which ones are
live.

## Running it as a kiosk

[docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) covers the Orange Pi 5 Pro setup:
slicer install, the systemd service, Chromium kiosk mode, USB drives, the full
API reference and troubleshooting.

> **Keep exactly one kiosk tab open.** Loading `/app` resets the shared
> working files, so a second tab can wipe a just-finished build's gcode.
> USB export fails safe (it refuses rather than writing the wrong file), but
> you'll need to re-run the build.

## Project layout

```
main.py              FastAPI backend: every pipeline, endpoint and integration
requirements.txt
.env.example         all configuration, with defaults
web/                 frontend served by main.py
  landing.html         marketing page  (/)
  index.html           kiosk app       (/app)
  fonts/, vendor/      self-hosted fonts and three.js
profiles/            OrcaSlicer + CuraEngine profiles for Neptune 4 Pro / Plus
scripts/
  install_orca.sh      fetch an OrcaSlicer build matching this machine
  seed_memory.py       seed FalkorDB with sample builds for a demo
  setup_supabase.py    one-time Supabase bucket setup
  snyk_scan.sh         dependency + code security scan
deploy/
  start.sh             start the server and Chromium in kiosk mode
  conjure-kiosk.service  systemd unit that runs start.sh
docs/DEPLOYMENT.md   kiosk deployment guide
tests/               smoke tests (pytest), run by CI
PRODUCT.md, DESIGN.md  product brief and design system
```

Runtime files — `output/` (current model, gcode, gallery files), `logs/` and
the SQLite gallery `conjure.db` — are created on first run and gitignored.

## Tech

FastAPI · Uvicorn · trimesh · Three.js · OpenSCAD · OrcaSlicer / CuraEngine ·
Moonraker · Anthropic Claude · Meshy · ElevenLabs · FalkorDB · Linkup ·
Supabase · InsForge · SQLite

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Report security issues privately as
described in [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE). Bundled third-party code and fonts keep their own licenses;
see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
