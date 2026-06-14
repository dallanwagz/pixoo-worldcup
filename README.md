# 🏆 Pixoo World Cup 2026 Display

Turn two **Divoom Pixoo** screens into a live World Cup scoreboard: during each
match the two screens show the competing nations' flags (with the country names
scrolling by); between matches they spin the official **Trionda** ball and break
into a **VAI / BRASIL!!!** chant.

Works over the Pixoo's built-in **Wi-Fi HTTP API** — no Bluetooth, no Divoom
account, no soldering. Just two Pixoos on your Wi-Fi and a computer (or a
Raspberry Pi) to run this.

![what it does: flags during games, spinning ball between](#)

## Easiest path: let Claude do it

Open this folder in **Claude Code** and say *"set this up on my Pixoos."*
Claude will read `CLAUDE.md`, install the dependencies, find your Pixoos, write
your config, test the screens, and start it running (and can install it as an
always-on service). That's it.

## Manual quick start

Requires Python 3.9+ (3.11+ recommended).

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# 1) find your two Pixoo IPs (both powered on, same Wi-Fi as this computer)
.venv/bin/python pixoo.py discover
.venv/bin/python pixoo.py test 192.168.1.50     # screen flashes green

# 2) configure
cp config.example.json config.json
#   edit config.json: set box1_ip, box2_ip, timezone

# 3) run it
.venv/bin/python daemon.py
```

`box1` shows the first team of each match, `box2` the second.

## Configuration (`config.json`)

| key | meaning |
|---|---|
| `box1_ip` / `box2_ip` | the two Pixoo IP addresses |
| `size` | `16` for Pixoo 16 (also supports `32` / `64`) |
| `brightness` | 0–100 |
| `timezone` | IANA name (e.g. `America/New_York`); `null` = this machine's local time |
| `chant` | `true` for the VAI/BRASIL bit between games, `false` for just the ball |

## How it works

- **During a match** (kickoff → +2h): box1 = team A flag, box2 = team B flag,
  each periodically scrolling the country name, then back to the flag.
- **Between matches:** both screens spin the Trionda ball, punctuated by the
  VAI / BRASIL!!! chant.
- The full group-stage schedule is built in (`fixtures.py`). Times are stored in
  US Eastern and converted to your timezone. Knockout matchups fill in as the
  bracket is decided — add them to `_RAW` in `fixtures.py`.

## Always-on

To keep it running on a wall display, install it as a service — a Raspberry Pi
is perfect. Ask Claude to set up the service for your OS (systemd / launchd /
Task Scheduler), or see `CLAUDE.md` for the templates.

## Notes & limits

- Animations are capped at ~40 frames (the device crashes above that); the ball,
  names, and chant are all under it.
- Two screens can only show one match at a time; when games overlap, the most
  recently kicked-off match wins.
- Pixoos can nap off Wi-Fi when idle; the daemon just retries on the next loop.

Made for a Timebox-Mini setup that's been upgraded to Pixoos. Enjoy the
tournament! 🇧🇷⚽
