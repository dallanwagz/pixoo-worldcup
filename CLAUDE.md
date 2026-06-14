# Pixoo World Cup display — agent guide

You are helping the user deploy and run a two-screen **World Cup 2026** display
on **Divoom Pixoo** devices (default **Pixoo 16**, 16×16). Two Pixoos sit side
by side: during each live match they show the two teams' flags (with the
country name scrolling periodically); between matches they spin the official
"Trionda" ball and do a fun VAI / BRASIL!!! chant.

Everything talks the **Pixoo local HTTP API over Wi-Fi** — no Bluetooth, no
reverse engineering, no Divoom account needed. Each Pixoo is just an IP on the
LAN you POST JSON to (`http://<ip>/post`).

## Your job, step by step

1. **Check Python + deps.** Need Python 3.9+ (3.11+ ideal for `zoneinfo`).
   `pip install -r requirements.txt` (installs `requests`, `Pillow`). Prefer a
   venv: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`,
   then use `.venv/bin/python` for everything below.

2. **Find the two Pixoo IPs.** Both Pixoos must be powered on and on the SAME
   Wi-Fi/LAN as this machine. Run `python pixoo.py discover` — it lists
   `<ip>\t<name>` for every Divoom device on the LAN. If discovery returns
   nothing (some networks block the cloud lookup), get each IP from the Divoom
   app (device settings) or the router's client list. Confirm each with
   `python pixoo.py test <ip>` — the screen should flash solid green.

3. **Write config.json.** Copy `config.example.json` to `config.json` and set:
   - `box1_ip`, `box2_ip` — the two Pixoo IPs. box1 shows the FIRST team of
     each fixture, box2 the SECOND.
   - `size` — 16 for Pixoo 16 (use 32 / 64 for bigger Pixoos; everything
     re-renders at that resolution automatically).
   - `brightness` 0–100, `timezone` (IANA name, or null for this machine's
     local time), `chant` true/false.

4. **Smoke-test the render pipeline (no device needed).** Run
   `python -c "import ball,chant,flags,fixtures,font5; print('ok', len(fixtures.all_matches()), 'matches')"`.
   You can also confirm a flag renders: see `flags.get_flag("Brazil", 16)`.

5. **Run it.** `python daemon.py`. It loops forever: live match → flags+names,
   else ball + chant. Watch the log lines (`LIVE …`, `idle (next match …)`).
   Ctrl-C to stop. Confirm both screens light up with the right content.

6. **Make it always-on (offer this).** Install a service so it survives reboots:
   - **Linux / Raspberry Pi:** create a systemd service
     (`Type=simple`, `Restart=always`, `WorkingDirectory=<this folder>`,
     `ExecStart=<venv>/bin/python <folder>/daemon.py`,
     `WantedBy=multi-user.target`), then
     `sudo systemctl enable --now pixoo-wc.service`.
   - **macOS:** a LaunchAgent plist running the same command with
     `KeepAlive=true`, loaded via `launchctl`.
   - **Windows:** Task Scheduler "at log on", or NSSM.
   Pick the one matching the user's OS and generate the unit for them.

## How it behaves

- **Match window** = kickoff → +2 hours (see `WINDOW` in `daemon.py`). The
  current/most-recent kickoff wins if two matches overlap (two screens can only
  show one match).
- **Per-screen change detection:** the daemon only re-pushes a screen when its
  content should change, so it's light on the network.
- Timing knobs at the top of `daemon.py`: `FLAG_HOLD`, `NAME_HOLD`, `BALL_HOLD`,
  `VAI_GAP`, `DANCE`.

## Files

- `pixoo.py` — HTTP transport (`Pixoo` class: `push_image`, `push_pil_frames`,
  `set_brightness`, `screen`; `discover()`). **≤40 frames per animation** —
  the device crashes above that; the transport caps it.
- `flags.py` — all 48 nations, size-aware (`get_flag(name, size)`).
- `ball.py` — 3D Trionda sphere (`build(size, n, rev)`).
- `chant.py` — `build_vai(size)`, `build_brasil(size)`.
- `font5.py` — A–Z pixel font + `scroll_text(text, size, …)` for country names.
- `fixtures.py` — WC 2026 group-stage schedule (ET times; converted to local).
  Knockout matchups are TBD — add rows to `_RAW` as results come in.
- `daemon.py` — the driver. `config.json` — device + behavior settings.

## Common issues

- **`requests`/`Pillow` missing** → install requirements.
- **`discover` empty** → enter IPs manually (app/router); the rest works fine.
- **A push errors / screen unresponsive** → the daemon logs and retries next
  loop; check the Pixoo is awake and reachable (`ping <ip>`,
  `python pixoo.py test <ip>`). Pixoos can drop off Wi-Fi if asleep.
- **Animation looks cut off** → it exceeded ~40 frames; reduce frame counts
  (the ball/name/chant are already under the cap).
- **Wrong time / no matches detected** → set `timezone` in config to the user's
  IANA zone; verify with the `idle (next match …)` log line.

Keep edits minimal and platform-appropriate; the user just wants it on the wall
showing the games.
