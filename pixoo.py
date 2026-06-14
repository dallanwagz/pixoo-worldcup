#!/usr/bin/env python3
"""Divoom Pixoo local HTTP transport (Pixoo 16/32/64).

No Bluetooth, no reverse engineering — talks the official Wi-Fi REST API.
A Pixoo on the same LAN exposes `http://<ip>/post`; we POST JSON commands.

Frames are raw RGB bytes (size*size*3), base64-encoded into `PicData`.
An animation is N frames sharing one PicID, each with PicOffset 0..N-1.
"""

import base64
import json

import requests

# Device crashes above ~40 frames; keep animations under this.
MAX_FRAMES = 40


class Pixoo:
    def __init__(self, ip, size=16, timeout=6):
        self.ip = ip
        self.size = size
        self.timeout = timeout
        self.url = f"http://{ip}/post"
        self._pic_id = 1
        self._pushes = 0
        try:
            self._pic_id = self.get_gif_id()
        except Exception:
            pass

    # -------------------------------------------------- low level
    def _post(self, payload):
        r = requests.post(self.url, json.dumps(payload), timeout=self.timeout)
        r.raise_for_status()
        data = r.json()
        if data.get("error_code", 0) != 0:
            raise RuntimeError(f"Pixoo {self.ip} error: {data}")
        return data

    def get_gif_id(self):
        return int(self._post({"Command": "Draw/GetHttpGifId"})["PicId"])

    def reset_gif_id(self):
        self._post({"Command": "Draw/ResetHttpGifId"})
        self._pic_id = 1

    # -------------------------------------------------- frames
    @staticmethod
    def image_to_rgb(img, size):
        """PIL image -> raw RGB bytes for a size x size frame."""
        if img.size != (size, size):
            img = img.resize((size, size))
        return img.convert("RGB").tobytes()

    def push_image(self, img):
        """Send one static PIL image (held until next push)."""
        self.push_frames([self.image_to_rgb(img, self.size)], speed_ms=1000)

    def push_frames(self, frames_rgb, speed_ms=100):
        """frames_rgb: list of raw RGB byte strings (size*size*3 each)."""
        n = len(frames_rgb)
        if n == 0:
            return
        if n > MAX_FRAMES:
            frames_rgb = frames_rgb[:MAX_FRAMES]
            n = MAX_FRAMES
        # fresh, monotonically increasing id for this animation
        self._pushes += 1
        if self._pushes % 32 == 0:
            self.reset_gif_id()
        self._pic_id += 1
        pid = self._pic_id
        for i, frame in enumerate(frames_rgb):
            self._post({
                "Command": "Draw/SendHttpGif",
                "PicNum": n,
                "PicWidth": self.size,
                "PicOffset": i,
                "PicID": pid,
                "PicSpeed": speed_ms,
                "PicData": base64.b64encode(frame).decode(),
            })

    def push_pil_frames(self, images, speed_ms=100):
        self.push_frames([self.image_to_rgb(im, self.size) for im in images],
                         speed_ms)

    # -------------------------------------------------- device
    def set_brightness(self, level):           # 0..100
        self._post({"Command": "Channel/SetBrightness",
                    "Brightness": max(0, min(100, int(level)))})

    def screen(self, on=True):
        self._post({"Command": "Channel/OnOffScreen",
                    "OnOff": 1 if on else 0})

    def reboot(self):
        self._post({"Command": "Device/SysReboot"})


def discover(timeout=10):
    """Return [(name, ip), ...] for Pixoo devices on the same LAN.
    Uses Divoom's cloud endpoint; must run on the same network as the devices.
    """
    r = requests.get("https://app.divoom-gz.com/Device/ReturnSameLANDevice",
                     timeout=timeout)
    out = []
    for d in r.json().get("DeviceList", []):
        out.append((d.get("DeviceName", "Pixoo"), d.get("DevicePrivateIP")))
    return out


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "discover":
        for name, ip in discover():
            print(f"{ip}\t{name}")
    elif len(sys.argv) > 2 and sys.argv[1] == "test":
        from PIL import Image
        p = Pixoo(sys.argv[2])
        img = Image.new("RGB", (p.size, p.size), (0, 120, 60))
        p.push_image(img)
        print(f"pushed test frame to {sys.argv[2]}")
    else:
        print("usage: pixoo.py discover | pixoo.py test <ip>")
