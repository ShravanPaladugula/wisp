# Deploying the Wisp kiosk

How to run Wisp as a walk-up kiosk on an Orange Pi 5 Pro (or any Linux box with
a touchscreen). For a local dev setup, the [README](../README.md) is enough.

## Hardware

| Component | Spec |
|-----------|------|
| SBC | Orange Pi 5 Pro (8 GB RAM) |
| OS | Ubuntu 22.04 (arm64) |
| Printer | Elegoo Neptune 4 Pro / 4 Plus |
| USB | FAT32-formatted drive in any USB-A port |
| Display | 1080p touchscreen via HDMI |
| Browser | Chromium in kiosk mode, fullscreen |

## First-time setup

The paths below assume the repo is cloned to `/home/orangepi/conjure-kiosk`,
which is what `deploy/conjure-kiosk.service` expects. Clone elsewhere and you
must edit that file to match.

```bash
# 1. Clone
git clone https://github.com/ShravanPaladugula/wisp.git ~/conjure-kiosk
cd ~/conjure-kiosk

# 2. Python environment
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 3. Secrets
cp .env.example .env
nano .env                  # MESHY_API_KEY at minimum; ANTHROPIC_API_KEY for Engineer mode

# 4. Slicer — try OrcaSlicer, fall back to CuraEngine
./scripts/install_orca.sh  # tells you if no arm64 build will run on this OS
sudo apt install -y cura-engine

# 5. CAD + audio
sudo apt install -y openscad espeak mpg123
```

`scripts/install_orca.sh` explains the catch: OrcaSlicer's aarch64 AppImages
need Ubuntu 24.04's glibc, so on 22.04 the kiosk usually slices with
CuraEngine. That fallback is automatic — leave `ORCASLICER_PATH` pointing at a
path that does not exist.

## Running

```bash
.venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
```

```bash
curl http://localhost:8000/api/health
# {"status":"ok","db":true,"model_count":3,"disk_free_gb":42.1,"api_keys":{...}, ...}
```

## Autostart (systemd)

`deploy/start.sh` starts uvicorn, waits for it, then opens Chromium in kiosk
mode on `http://localhost:8000`; when Chromium exits it stops the server.
`deploy/conjure-kiosk.service` runs that script on login to the graphical
session and restarts it if it dies.

```bash
sudo cp deploy/conjure-kiosk.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now conjure-kiosk
```

Logs go to `logs/server.log` (uvicorn) and `logs/kiosk.log` (the service).

## USB drives

- FAT32, mounted under `/media/` (auto-mounted by `udisks2`).
- The app checks each mount with `lsblk` / `diskutil` so optical drives and
  phone MTP mounts are not offered as targets.
- Files written to the drive root: `conjure_print.gcode` (sliced print) and
  `conjure_model.stl` (raw model).
- Give the kiosk user access: `sudo usermod -aG plugdev,disk orangepi`.

**Keep exactly one kiosk tab open.** A tab loading `/app` calls
`POST /api/reset`, which deletes the shared working files including
`output/model.gcode`. A second tab can therefore wipe a just-finished
Engineer build. It fails safe — USB export re-checks the file on disk and
returns `409 "No gcode file on disk"` rather than writing the wrong object —
but you have to re-run the build.

## Updating

```bash
cd ~/conjure-kiosk
git pull
.venv/bin/pip install -r requirements.txt
sudo systemctl restart conjure-kiosk
```

## API reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` , `/landing` | GET | Marketing landing page |
| `/app` | GET | Kiosk app |
| `/events` | GET | Server-sent events: pipeline progress |
| `/api/health` | GET | DB, disk, configured keys, printer, memory, telemetry status |
| `/api/state` | GET | Current Speak-mode pipeline state |
| `/api/generate` | POST | Start generation `{"prompt": "..."}` |
| `/api/search-models` | POST | Search Printables / Thingiverse |
| `/api/use-library-model` | POST | Load a library model as the active model |
| `/api/status/{task_id}` | GET | Meshy task status |
| `/api/model/glb`, `/api/model/stl` | GET | Current model |
| `/api/slice` | POST | Slice the current model |
| `/api/download/stl`, `/api/download/gcode` | GET | Download current files |
| `/api/usb/status`, `/api/usb/list` | GET | Detected USB drives |
| `/api/copy-stl` | POST | Copy the STL to USB |
| `/api/usb/export-gcode` | POST | Copy the gcode to USB |
| `/api/printer` | GET | Moonraker printer status |
| `/api/print-now` | POST | Send the gcode to the printer |
| `/api/engineer/trigger` | POST | Start an Engineer build |
| `/api/engineer/status` | GET | Engineer build progress and logs |
| `/api/engineer/reset` | POST | Reset Engineer state |
| `/api/memory/similar` | GET | Similar past builds from graph memory |
| `/api/models` | GET | Gallery of generated models |
| `/api/models/{id}/select` | POST | Make a gallery model active |
| `/api/models/{id}` | DELETE | Remove a gallery model |
| `/api/speak` | POST | TTS `{"text": "..."}` |
| `/api/settings/voice` | GET/POST | Voice on/off |
| `/api/usage` | GET | LLM token usage and cost |
| `/api/reset` | POST | Reset state and clear working files |

## Troubleshooting

**Microphone does nothing.** Chromium only allows the mic on HTTPS or
`localhost`. Open `http://localhost:8000`, never a `file://` URL.

**Model comes out the wrong shape.** `build_meshy_prompt()` in `main.py`
rewrites the spoken prompt before it goes to Meshy. The `[Meshy]` lines in the
server log show exactly what was sent.

**Slicing fails.** Check `ORCASLICER_PATH` / `CURAENGINE_PATH` in `.env`. The
OrcaSlicer CLI uses the flattened presets in `profiles/flat_*.json`;
CuraEngine uses `profiles/<PRINTER_PROFILE>_cura.def.json`.

**Engineer mode stops at "No CAD could be generated".** It needs
`ANTHROPIC_API_KEY` with available credit, and `openscad` installed at
`OPENSCAD_PATH`.

**ElevenLabs 401.** Key expired or out of credit. The kiosk falls back to
`espeak` until you update `ELEVENLABS_API_KEY` and restart.

**STL missing from cloud storage.** Files over 20 MB skip the InsForge upload.
The model is still available locally and on USB.
