# IDRA

[![Tests](https://github.com/theraghavraman/IDRA/actions/workflows/tests.yml/badge.svg)](https://github.com/theraghavraman/IDRA/actions/workflows/tests.yml)

IDRA (Intelligent Data Recording Agent) records a desktop session and turns it into a dataset for training computer-use agents. It captures the screen video plus mouse, keyboard, window and browser events. Then you can review the session, split it into tasks and export clean trajectories. There's no upload or telemetry. Recordings only go to a folder you choose.

Current version: 0.9.3-rc2. It's source only for now; there are no signed installers.

## Where it stands

**Tested:**

- CI on Linux (Python 3.11 and 3.13), including real FFmpeg screen capture on a virtual display.
- CI on macOS arm64.
- The full suite, including the PyQt6 GUI tests, and the synthetic demo on an M2 Mac.

**Not tested yet:**

- A real recording on a physical Mac or Windows PC with screen permissions granted.
- Recordings several hours long.
- Windows in general.
- Signed builds.

mypy passes cleanly (`python -m mypy`), including with `--platform win32` and `--platform darwin`.

## Running from source

You need Python 3.11–3.14 and FFmpeg (with `libx264` and `ffprobe`) on your PATH.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip install --no-deps --no-build-isolation -e .
python -m playwright install chromium   # only for browser event capture
python -m idra diagnostics
python -m idra gui
```

Platform notes are in [docs/MACOS_SETUP.md](docs/MACOS_SETUP.md) and [docs/PLATFORMS.md](docs/PLATFORMS.md).

To try the whole pipeline without recording your screen, run the synthetic demo. It feeds a fake capture through the real encoder, validator and exporter:

```bash
PYTHONPATH=src python -m idra --storage ./demo-recordings demo --seconds 3 --export ./demo-dataset
PYTHONPATH=src python -m idra verify-export ./demo-dataset
```

To build an app yourself: `Build IDRA (macOS).command`, `./build-idra-linux.sh` or `Build IDRA (Windows).bat`. The result is unsigned and meant for personal use (see Licensing below).

## Recording

1. In **Settings**, choose a storage folder, check FFmpeg and OS permissions, and optionally mask parts of the screen.
2. In the **Recording studio**, name the session, write the task, and choose what to capture. Mouse is on by default. Keyboard is off by default, and when it's on it only records key categories, not the actual text. Confirm consent, then start.
3. While recording, **Pause** before anything private and **Resume** afterwards. You can add notes or task boundaries. Stop with **Stop and finalize** or `Ctrl+Alt+Shift+F8`.
4. In the **Session explorer** and **Timeline**, step through the events alongside the video. You can also recover a session that was interrupted.
5. In the **Dataset studio**, check quality, set train/validation/test splits and export.

The same things work from the CLI:

```bash
python -m idra --storage ./local-recordings list
python -m idra --storage ./local-recordings validate SESSION_UUID --full-decode
python -m idra --storage ./local-recordings export SESSION_UUID --out ./dataset
python -m idra --storage ./local-recordings recover SESSION_UUID --confirm
```

If IDRA crashes mid-recording, the original video is left alone and a clean copy is cut to match the frame journal. Nothing is filled in or made up.

## Privacy

- Recordings only go to the folder you pick. Don't commit them, or your `~/.idra/settings.json`.
- Text that looks like a secret (API keys, tokens, passwords) is redacted from the event data, and URLs are cut down to their origin. This is best effort, so look at an export before you share it.
- More in [docs/PRIVACY.md](docs/PRIVACY.md). To report a security issue, see [SECURITY.md](SECURITY.md).

## Tests

```bash
QT_QPA_PLATFORM=offscreen PYTHONPATH=src python -m pytest -q
```

Tests that need a real display, input hooks or packaging tools skip themselves when those aren't there.

## Licensing

IDRA's own code is MIT. PyQt6 is GPLv3 (or commercial), and FFmpeg built with libx264 is GPL. Publishing the source is fine, but if you distribute built apps, those licenses apply. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Layout

```text
src/idra/
  app/             lifecycle, settings, CLI
  ui/              PyQt6 studio
  capture/         MSS and FFmpeg capture
  inputs/          mouse/keyboard hooks, active-window context
  browser/         managed Chromium for DOM events
  storage/         SQLite indexes, journals, crash recovery
  datasets/        validation and export
  privacy/         redaction, URL trimming, pixel masks
```

Architecture and schema notes are in [docs/](docs/).
