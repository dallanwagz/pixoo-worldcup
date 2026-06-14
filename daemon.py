#!/usr/bin/env python3
"""World Cup 2026 two-Pixoo display driver.

During a match window (kickoff -> +2h): box1 shows team A's flag and
periodically scrolls its country name; box2 does team B. Between matches:
a spinning Trionda ball, punctuated by a VAI / BRASIL!!! chant.

All over the Pixoo local HTTP API (Wi-Fi) — configure device IPs in
config.json. Runs as a long-lived loop; install as a service for always-on.
"""

import datetime
import json
import os
import sys
import time
from zoneinfo import ZoneInfo

import ball
import chant
import fixtures
import flags
import font5
from pixoo import Pixoo

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(HERE, "config.json")
WINDOW = datetime.timedelta(hours=2)

# timing (seconds)
FLAG_HOLD = 11
NAME_HOLD = 5
BALL_HOLD = 6
VAI_GAP = 1
DANCE = 6
LOOP_IDLE = 1.0


def log(msg):
    print(f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S}  {msg}", flush=True)


def load_config():
    with open(CONFIG) as f:
        cfg = json.load(f)
    cfg.setdefault("size", 16)
    cfg.setdefault("brightness", 75)
    cfg.setdefault("timezone", None)
    cfg.setdefault("chant", True)
    return cfg


class Display:
    """One Pixoo, tracking what it currently shows so we only push on change."""

    def __init__(self, ip, size, brightness):
        self.ip = ip
        self.size = size
        self.dev = Pixoo(ip, size)
        try:
            self.dev.set_brightness(brightness)
        except Exception as e:
            log(f"  {ip} brightness failed: {e}")
        self.content = None

    def show_static(self, key, img):
        if self.content == key:
            return
        self.dev.push_image(img)
        self.content = key

    def show_anim(self, key, frames, speed=120):
        if self.content == key:
            return
        self.dev.push_pil_frames(frames, speed)
        self.content = key

    def force(self):
        self.content = None


def live_match(now):
    live = [m for m in fixtures.all_matches()
            if m.kickoff <= now < m.kickoff + WINDOW]
    return max(live, key=lambda m: m.kickoff) if live else None


def next_match(now):
    up = [m for m in fixtures.all_matches() if m.kickoff > now]
    return min(up, key=lambda m: m.kickoff) if up else None


def main():
    cfg = load_config()
    size = cfg["size"]
    tz = ZoneInfo(cfg["timezone"]) if cfg["timezone"] else \
        datetime.datetime.now().astimezone().tzinfo
    box1 = cfg["box1_ip"]
    box2 = cfg["box2_ip"]
    log(f"World Cup Pixoo daemon: box1={box1} box2={box2} size={size}")

    d1 = Display(box1, size, cfg["brightness"])
    d2 = Display(box2, size, cfg["brightness"])

    # prebuilt idle content
    ball_frames = ball.build(size=size, n=24, rev=1)
    vai_frames = chant.build_vai(size=size)
    bra_frames = chant.build_brasil(size=size)
    flag_cache, name_cache = {}, {}

    def flag(team):
        if team not in flag_cache:
            flag_cache[team] = flags.get_flag(team, size)
        return flag_cache[team]

    def name(team):
        if team not in name_cache:
            # step=2 keeps even long names (SAUDI ARABIA) under the ~40-frame cap
            name_cache[team] = font5.scroll_text(team.upper(), size, step=2)
        return name_cache[team]

    def safe(fn):
        try:
            fn()
        except Exception as e:
            log(f"  push error: {type(e).__name__} {e}")

    last_desc = None
    while True:
        now = datetime.datetime.now(tz)
        m = live_match(now)

        if m:                                    # match: flag <-> country name
            if last_desc != f"{m.a} v {m.b}":
                log(f"LIVE {m.a} v {m.b} ({m.label})")
                last_desc = f"{m.a} v {m.b}"
            fa, fb = flag(m.a), flag(m.b)
            if fa:
                safe(lambda: d1.show_static(f"flag:{m.a}", fa))
            if fb:
                safe(lambda: d2.show_static(f"flag:{m.b}", fb))
            time.sleep(FLAG_HOLD)
            if not live_match(datetime.datetime.now(tz)):
                continue
            safe(lambda: d1.show_anim(f"name:{m.a}", name(m.a)))
            safe(lambda: d2.show_anim(f"name:{m.b}", name(m.b)))
            time.sleep(NAME_HOLD)
            continue

        # idle: ball, optionally punctuated by the VAI / BRASIL chant
        if last_desc != "idle":
            log(f"idle (next match {next_match(now)})")
            last_desc = "idle"
        safe(lambda: d1.show_anim("ball", ball_frames))
        safe(lambda: d2.show_anim("ball", ball_frames))
        time.sleep(BALL_HOLD)
        if not cfg["chant"] or live_match(datetime.datetime.now(tz)):
            continue
        safe(lambda: d1.show_anim("vai", vai_frames))
        time.sleep(VAI_GAP)
        safe(lambda: d2.show_anim("brasil", bra_frames))
        time.sleep(DANCE)


if __name__ == "__main__":
    if not os.path.exists(CONFIG):
        sys.exit("No config.json — copy config.example.json to config.json "
                 "and set your two Pixoo IPs (run `python pixoo.py discover`).")
    main()
