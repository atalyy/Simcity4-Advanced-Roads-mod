"""Build the original Anatolian Urban Road artwork as SC4 network textures."""
import argparse
from io import BytesIO
import math
from pathlib import Path
from random import Random
import struct
import tempfile

from PIL import Image

from dbpf import FSH, open_package, write_package

NETWORK_GROUP = 0x1ABE787D
TILES = {
    0x00004B00: "straight",
    0x00000300: "end",
    0x00000F00: "bend",
    0x00005700: "tee",
    0x00020700: "cross",
}
ZOOMS = (8, 16, 32, 64, 128)
# Alt appearance 0 is the base tile, 1–3 are the original Road alternatives.
APPEARANCES = (0, 1, 2, 3)
ROOT = Path(__file__).resolve().parents[1]
NAME = "SC4-Advanced-Roads-v0.1.dat"
NAM_NAME = "SC4-Advanced-Roads-AVE2-v0.1.dat"
NAM_TILES = {0x51010000: "straight", 0x51010100: "end", 0x51010800: "bend"}
WHITE = (223, 223, 210)
ASPHALT = (64, 66, 67)
PAVEMENT = (148, 145, 137)


def street_geometry(style, x, y):
    """Return lateral distance from center of carriageway and distance along its axis."""
    if style == "straight":
        return abs(x - 64), y
    if style == "end":
        return math.hypot(x - 64, max(0, 104 - y)), y
    if style == "bend":
        radius = math.hypot(128 - x, 128 - y)
        angle = math.atan2(128 - y, 128 - x)
        return abs(radius - 64), angle * 256 / math.pi
    vertical = abs(x - 64)
    horizontal = abs(y - 64)
    if style == "tee" and x < 64:
        return vertical, y
    return (vertical, y) if vertical < horizontal else (horizontal, x)


def marking(style, x, y, lateral, along):
    if style in ("tee", "cross"):
        # Each approach gets one zebra before the intersection. Its center stays clear.
        approaches = [(x, y), (x, 128 - y), (y, 128 - x)]
        if style == "cross":
            approaches.append((y, x))
        for across, depth in approaches:
            if abs(across - 64) < 26 and 7 <= depth < 14:
                return (across + 1) % 8 < 4
            if abs(across - 64) < 1.15 and depth < 5:
                return True
        return False
    if style == "end" and y < 110:
        return False
    dash = min(along % 64, 64 - along % 64) < 15
    return (lateral < 1.25 and dash) or 27.8 <= lateral < 29.2


def surface(style, x, y, variant, noise):
    lateral, along = street_geometry(style, x, y)
    width = 40 if variant == 0 else 46
    if lateral >= width:
        return (0, 0, 0, 0)
    if marking(style, x, y, lateral, along):
        base = WHITE
    elif lateral < 32:
        base = ASPHALT
        # Periodic twin wheel tracks for seamless adjacent straight tiles.
        noise -= round(3.0 * math.exp(-((lateral - 17) / 6) ** 2))
    elif lateral < 33.25:
        base = (108, 106, 101)
    elif lateral < 35:
        base = (176, 171, 156)
    else:
        seam = int(along) % 8 == 0 or (variant > 1 and int(lateral) == 40)
        base = tuple(value - 14 for value in PAVEMENT) if seam else PAVEMENT
    return (*(max(0, min(255, value + noise)) for value in base), 255)


def divided_surface(style, x, y, variant, noise):
    if style == "end":
        center = math.hypot(x - 64, max(0, 66 - y))
        along = y
    else:
        center, along = street_geometry(style, x, y)
    lateral = abs(center - 34)
    if lateral < 16:
        base = WHITE if 12.7 <= lateral < 14.1 else ASPHALT
    elif lateral < 19:
        base = (170, 166, 152)
    elif lateral < (20 if variant == 0 else 23):
        base = PAVEMENT if int(along) % 8 else (128, 125, 119)
    elif style != "end" and center < 8:
        base = (102, 104, 85) if int(along) % 8 else (125, 123, 108)
    else:
        return (0, 0, 0, 0)
    return (*(max(0, min(255, value + noise)) for value in base), 255)


def render(style, variant, paint=surface):
    scale = 2
    size = ZOOMS[-1] * scale
    rng = Random(91473)
    grain = [[round(rng.triangular(-11, 11)) for _ in range(128)] for _ in range(128)]
    pixels = bytearray()
    for row in range(size):
        for column in range(size):
            x, y = (column + 0.5) / scale, (row + 0.5) / scale
            pixels.extend(paint(style, x, y, variant, grain[int(y)][int(x)]))
    return Image.frombytes("RGBA", (size, size), bytes(pixels))


def dxt3_blocks(image):
    """Encode a BC2/DXT3 bitmap and verify its round trip through Pillow."""
    dds = BytesIO()
    image.save(dds, format="DDS", pixel_format="DXT3")
    blob = dds.getvalue()
    width, height = image.size
    blocks = blob[128:]
    if blob[84:88] != b"DXT3" or len(blocks) != width * height:
        raise ValueError("DDS writer did not produce the expected DXT3 block data")
    dds.seek(0)
    with Image.open(dds) as decoded:
        decoded.load()
        if decoded.size != image.size or decoded.getextrema()[-1][0] > 32 and image.getextrema()[-1][0] == 0:
            raise ValueError("DXT3 round trip lost the original texture dimensions or transparency")
    return blocks


def as_fsh(image, mipmaps=0):
    """Wrap a BC2/DXT3 bitmap and optional embedded mipmaps in an FSH."""
    width, height = image.size
    blocks = dxt3_blocks(image)
    for level in range(1, mipmaps + 1):
        size = width >> level, height >> level
        if min(size) < 4:
            raise ValueError("DXT3 mipmap size is below one compression block")
        blocks += dxt3_blocks(image.resize(size, Image.Resampling.LANCZOS))
    bitmap_head = struct.pack("<I6H", ((len(blocks) + 16) << 8) | 0x61, width, height, 0, 0, 0, mipmaps << 12)
    return (struct.pack("<4sII4s4sI", b"SHPI", 40 + len(blocks), 1, b"G264", b"0000", 24)
            + bitmap_head + blocks)


def generate(output, source_textures, tiles, paint, name, preview_name):
    output.mkdir(parents=True, exist_ok=True)
    resources = {}
    previews = Image.new("RGB", (len(tiles) * 128, 128), "#837765")
    with open_package(source_textures, read_directory=False) as source:
        for col, (base, style) in enumerate(tiles.items()):
            appearances = [(variant * 16, variant) for variant in APPEARANCES]
            if paint is divided_surface:
                appearances.append((0xA, 0))
            for offset, variant in appearances:
                if (FSH, NETWORK_GROUP, base + offset + 4) not in source.entries:
                    if offset == 0:
                        raise ValueError(f"Expected base game texture {base:08X} is missing")
                    continue
                texture = render(style, variant, paint)
                if offset == 0:
                    thumb = texture.resize((128, 128), Image.Resampling.LANCZOS)
                    previews.paste(thumb, (col * 128, 0), thumb)
                for zoom, size in enumerate(ZOOMS):
                    key = FSH, NETWORK_GROUP, base + offset + zoom
                    if key not in source.entries:
                        raise ValueError(f"Missing source TGI {key}")
                    resources[key] = as_fsh(texture.resize((size, size), Image.Resampling.LANCZOS))
    with tempfile.TemporaryDirectory(dir=output) as temp:
        staged = Path(temp)
        write_package(staged / name, resources)
        previews.save(staged / preview_name)
        (staged / name).replace(output / name)
        (staged / preview_name).replace(output / preview_name)
    print(f"{output / name}: {len(resources)} FSH resources, five zoom levels, DBPF readback passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-textures", type=Path, required=True)
    parser.add_argument("--nam-ave2-textures", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    generate(args.output, args.game_textures, TILES, surface, NAME, "road-texture-preview.png")
    if args.nam_ave2_textures is not None:
        generate(args.output, args.nam_ave2_textures, NAM_TILES, divided_surface, NAM_NAME, "ave2-preview.png")
