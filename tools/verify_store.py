"""Verify the finished Google Play asset set."""

from pathlib import Path
import re

from PIL import Image

STORE = Path(__file__).resolve().parents[1] / "store"


def image_info(path, dims, byte_limit):
    with Image.open(path) as image:
        assert image.format in ("PNG", "JPEG"), path
        assert image.size in dims, (path,image.size)
        assert path.stat().st_size <= byte_limit, path
        assert image.convert("RGBA").getchannel("A").getextrema() == (255, 255), path


assert STORE.joinpath("feature-graphic.png").is_file()
image_info(STORE/"feature-graphic.png",{(1024,500)},15_000_000)
image_info(STORE/"app-icon.png",{(512,512)},1_024_000)
with Image.open(STORE/"app-icon.png") as icon:
    assert icon.mode=="RGBA" and icon.format=="PNG"
cases = {
    "phone": [(1080,1920)]*3,
    "foldable": [(1440,1440),(1600,1200),(1200,1920)],
    "desktop": [(1920,1080)]*4,
    "tablet-7": [(1920,1080)]*4,
    "tablet-10": [(1920,1080)]*4,
    "wear-os": [None]*8,
}
for folder, dimensions in cases.items():
    files=sorted(p for p in (STORE/folder).iterdir() if p.suffix.lower() in (".jpg",".jpeg",".png"))
    assert len(files)==len(dimensions),(folder,len(files))
    for path,expected in zip(files,dimensions):
        if expected is None:
            with Image.open(path) as im:
                w,h=im.size
            assert w==h and 384<=w<=3840,path
            expected=(w,h)
        image_info(path,{expected},8_000_000)
    print(f"{folder}: {len(files)}")

listing=(STORE/"listing-en.md").read_text(encoding="utf-8")
for header, limit in (("App name",30),("Release name",50),("Short description",80),("Full description",4000)):
    value=re.search(rf"## {header}\n\n(.*?)(?:\n##|\Z)",listing,re.S).group(1).strip()
    assert 0<len(value)<=limit,(header,len(value),limit)
    print(f"{header}: {len(value)}/{limit}")
notes=re.search(r"<en-US>\n(.*?)\n</en-US>",listing,re.S).group(1)
assert 0<len(notes)<=500
assert (STORE/"craft-watch-face-trailer.mp4").stat().st_size>100_000
print(f"Release notes: {len(notes)}/500")
