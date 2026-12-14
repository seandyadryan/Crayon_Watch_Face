"""Capture the Wear OS face from the 454 px round Wear OS emulator."""

import re
import sys
from xml.etree import ElementTree

from PIL import ImageChops, ImageStat, Image

from capture import PACKAGE, ROOT, adb, screenshot
from worlds import WORLDS

TARGETS = (0, 1, 2, 3, 8, 11, 19)


def command(serial, instruction):
    return adb(serial, "shell", instruction)


def row_positions(serial):
    xml = command(serial, "uiautomator dump /sdcard/craft-ui.xml >/dev/null && cat /sdcard/craft-ui.xml")
    positions = {}
    names = {world[0]: i for i,world in enumerate(WORLDS)}
    for node in ElementTree.fromstring(xml).iter("node"):
        name = node.get("text")
        if name in names:
            a,b,c,d = map(int, re.findall(r"\d+",node.attrib["bounds"]))
            if c-a>40 and 95 < (b+d)//2 < 410:
                positions[names[name]] = ((a+c)//2,(b+d)//2)
    return positions


def choose_world(serial, index):
    command(serial, "input swipe 220 210 220 210 800; sleep 0.6; input tap 225 409; sleep 1.6; input tap 220 375; sleep 0.65")
    for _ in range(24):
        positions = row_positions(serial)
        if index in positions:
            x,y = positions[index]
            command(serial, f"input tap {x} {y}; sleep 0.7; input swipe 10 220 385 220 330; sleep 0.9")
            return
        if not positions:
            raise RuntimeError("World selection list did not open.")
        stroke = "220 346 220 142" if index > max(positions) else "220 142 220 346"
        command(serial, f"input swipe {stroke} 435; sleep 0.45")
    raise RuntimeError(f"World {index+1} was not visible.")


def capture_world(serial, folder, index, position):
    im = screenshot(serial)
    if im.size != (454,454):
        raise ValueError("Use the Wear OS Large Round 454 px profile.")
    box = (105,95,349,270)
    source = ROOT/"shared/res/drawable-nodpi"/f"world_{index+1:02}.png"
    expected = Image.open(source).convert("RGB").resize(im.size)
    error = ImageStat.Stat(ImageChops.difference(expected.crop(box),im.crop(box))).mean
    if max(error) > 16:
        raise RuntimeError(f"Active face does not match {WORLDS[index][0]} ({error}).")
    slug = WORLDS[index][0].lower().replace(" ","-")
    im.save(folder/f"{position:02}-{slug}.png",optimize=True)
    print(f"Wear OS {position}: {WORLDS[index][0]}",flush=True)


def capture(serial):
    if not serial.startswith("emulator-"):
        raise ValueError("Capture requires a disposable Wear OS emulator.")
    folder = ROOT/"store/wear-os"
    folder.mkdir(parents=True,exist_ok=True)
    command(serial,"input keyevent KEYCODE_WAKEUP; dumpsys battery unplug; settings put system screen_off_timeout 1800000")
    command(serial,f"am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE --es operation set-watchface --es watchFaceId {PACKAGE}; sleep 1")
    for position,index in enumerate(TARGETS,1):
        try:
            capture_world(serial,folder,index,position)
        except RuntimeError:
            choose_world(serial,index)
            capture_world(serial,folder,index,position)
    command(serial,"settings put secure doze_always_on 1; input keyevent KEYCODE_SLEEP; sleep 2")
    im=screenshot(serial)
    colors=im.getcolors(454*454)
    black=max(count for count,color in colors if color==(0,0,0))
    assert black > 454*454*.85 and len(colors)>30, "Ambient screen did not show the clock."
    im.save(folder/"08-ambient.png",optimize=True)
    print("Wear OS 8: Always-on display",flush=True)


if __name__=="__main__":
    capture(sys.argv[1])
