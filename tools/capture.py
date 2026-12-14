"""Capture the companion in several Android window sizes on an emulator."""

import io
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from xml.etree import ElementTree

from PIL import Image

from worlds import WORLDS

ROOT = Path(__file__).resolve().parents[1]
ADB = Path(os.environ.get("ANDROID_HOME", Path(os.environ["LOCALAPPDATA"]) / "Android/Sdk")) / "platform-tools/adb.exe"
PACKAGE = "com.deploydulupulangnanti.craftwatch"
CASES = {
    "phone": [(1080, 1920, 440, 0, False), (1080, 1920, 440, 13, False),
              (1080, 1920, 440, 19, True)],
    "foldable": [(1440, 1440, 279, 11, False), (1600, 1200, 284, 4, False),
                 (1200, 1920, 480, 16, False)],
    "desktop": [(1920, 1080, 211, index, False) for index in (19, 5, 15, 9)],
    "tablet-7": [(1920, 1080, 320, index, False) for index in (8, 12, 0, 13)],
    "tablet-10": [(1920, 1080, 269, index, False) for index in (14, 18, 10, 17)],
}


def adb(serial, *args, data=None):
    return subprocess.run([str(ADB), "-s", serial, *args], input=data, timeout=45,
                          check=True, stdout=subprocess.PIPE).stdout


def screenshot(serial):
    return Image.open(io.BytesIO(adb(serial, "exec-out", "screencap", "-p"))).convert("RGB")


def save(image, folder, name):
    folder.mkdir(parents=True, exist_ok=True)
    image.save(folder / name, quality=95, subsampling=0, optimize=True)


def matches_preview(serial, index, ambient):
    description = f"{WORLDS[index][0]}, {'always-on' if ambient else 'live watch'} preview"
    try:
        hierarchy = adb(serial, "shell", "uiautomator dump /sdcard/craft-capture.xml >/dev/null && cat /sdcard/craft-capture.xml")
        return any(node.get("content-desc") == description for node in ElementTree.fromstring(hierarchy).iter("node"))
    except (ElementTree.ParseError, subprocess.CalledProcessError):
        return False


def capture(serial, groups, foldable=False, resume=False):
    if not serial.startswith("emulator-"):
        raise ValueError("Capture requires a disposable Android emulator.")
    adb(serial, "shell", "input", "keyevent", "KEYCODE_WAKEUP")
    adb(serial, "shell", "wm", "dismiss-keyguard")
    adb(serial, "shell", "svc", "power", "stayon", "true")
    adb(serial, "shell", "settings", "put", "system", "screen_off_timeout", "1800000")
    adb(serial, "shell", "settings", "put", "global", "sysui_demo_allowed", "1")
    adb(serial, "shell", "am broadcast -a com.android.systemui.demo -e command enter")
    adb(serial, "shell", "am broadcast -a com.android.systemui.demo -e command clock -e hhmm 1008")
    current = None
    try:
        if foldable:
            state_output = adb(serial, "shell", "cmd", "device_state", "print-states").decode()
            postures = {name: state for state, name in re.findall(r"identifier=(\d+), name='([^']+)'", state_output)}
            adb(serial, "shell", "cmd", "device_state", "state", postures["OPENED"])
        for category in groups:
            cases = CASES[category]
            for i, (w, h, density, index, ambient) in enumerate(cases, 1):
                folder = ROOT / ("build/captures/phone" if category == "phone" else f"store/{category}")
                filename = f"{i:02}.jpg"
                if resume and folder.joinpath(filename).exists():
                    continue
                if foldable and category == "foldable" and i == 3:
                    adb(serial, "shell", "cmd", "device_state", "state", postures["CLOSED"])
                    adb(serial, "shell", "input", "keyevent", "KEYCODE_WAKEUP")
                    adb(serial, "shell", "wm", "dismiss-keyguard")
                if current != (w, h, density):
                    adb(serial, "shell", "wm", "size", f"{w}x{h}")
                    adb(serial, "shell", "wm", "density", str(density))
                    current = (w, h, density)
                adb(serial, "shell", "am", "force-stop", PACKAGE)
                prefs = f'<map><int name="world" value="{index}"/><boolean name="ambient" value="{str(ambient).lower()}"/></map>'
                adb(serial, "shell", f"run-as {PACKAGE} sh -c 'mkdir -p shared_prefs && cat > shared_prefs/catalogue.xml'",
                    data=prefs.encode())
                start = adb(serial, "shell", f"input keyevent KEYCODE_WAKEUP; wm dismiss-keyguard; am start -n {PACKAGE}/.MainActivity")
                if b"Error:" in start:
                    raise RuntimeError(start.decode())
                for attempt in range(30):
                    photo = screenshot(serial)
                    if photo.size == (w, h) and photo.getpixel((3, h//8)) == (16, 23, 21) and matches_preview(serial, index, ambient):
                        photo = screenshot(serial)
                        break
                    if attempt in (5, 13):
                        adb(serial, "shell", "input keyevent KEYCODE_WAKEUP; wm dismiss-keyguard")
                    time.sleep(.4)
                else:
                    save(photo, ROOT/"build/qa", f"timeout-{category}-{i}.jpg")
                    raise RuntimeError(f"{category} {i} did not show the catalogue at {w}×{h}")
                save(photo, folder, filename)
                print(f"{category} {i} {w}x{h}", flush=True)
    finally:
        adb(serial, "shell", "wm", "size", "reset")
        adb(serial, "shell", "wm", "density", "reset")
        if foldable:
            adb(serial, "shell", "cmd", "device_state", "state", "reset")
        adb(serial, "shell", "svc", "power", "stayon", "false")
        adb(serial, "shell", "am broadcast -a com.android.systemui.demo -e command exit")


if __name__ == "__main__":
    groups = [arg for arg in sys.argv[2:] if not arg.startswith("--")]
    capture(sys.argv[1], groups or CASES, "--foldable" in sys.argv, "--resume" in sys.argv)
