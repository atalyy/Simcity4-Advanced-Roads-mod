"""Build original deck and FLUP entrance materials against local NAM 50 resources."""
import argparse
from collections import defaultdict
from dataclasses import dataclass
from math import ceil, floor, sin
from pathlib import Path
from random import Random
from struct import unpack_from
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFilter

from build_mod import as_fsh
from dbpf import FSH, SC4PATH, open_package, write_package
from grade_catalog import (
    BASE_DECKS, DECKS, DECK_MATERIALS, FLEX, GROUP, PACKAGE, PORTALS, PORTAL_TEXTURES,
    RHW_MATERIAL, RHW_MODELS, RHW_TEXTURES, SOURCE_PACKAGES, VIADUCT_MODELS,
)
from grade_mesh import blocks, material_ids, portal_faces

S3D = 0x5AD0E817
MODEL_GROUP = 0xBADB57F1
PATH_GROUP = 0xA966883F


@dataclass(frozen=True)
class CarPath:
    entry: int
    exit: int
    points: tuple


def car_paths(data):
    lines = [line.strip() for line in data.decode("ascii").splitlines()]
    lines = [line for line in lines if line and not line.startswith("--")]
    if lines[0] != "SC4PATHS" or lines[1] not in {"1.1", "1.2"}:
        raise ValueError("Unexpected SC4PATH version")
    offset = 5
    for _ in range(int(lines[2])):
        kind, _, entry, exit = map(int, lines[offset:offset + 4])
        offset += 5 if lines[1] == "1.2" else 4
        count = int(lines[offset])
        points = tuple(tuple(map(float, point.split(","))) for point in lines[offset + 1:offset + 1 + count])
        if len(points) != count or any(len(point) != 3 for point in points):
            raise ValueError("Malformed SC4PATH waypoints")
        offset += 1 + count
        if kind == 1:
            yield CarPath(entry, exit, points)


def model_materials(package, iid):
    model = package.read((S3D, MODEL_GROUP, iid))
    mats = dict(blocks(model))[b"MATS"]
    return {iid for slot in material_ids(mats) for iid in slot}


def verify_deck(package, model, material, elevation):
    if material not in model_materials(package, model):
        raise ValueError(f"Incorrect deck material on model {model:08X}")
    paths = list(car_paths(package.read((SC4PATH, PATH_GROUP, model))))
    through = [p for p in paths if p.entry != p.exit and p.entry != 255 and p.exit != 255]
    if not through or any(abs(point[2] - elevation) > 0.01 for route in through for point in route.points):
        raise ValueError(f"Expected car paths at {elevation:g} m on {model:08X}")
    print(f"SC4PATH {model:08X}: {len(through)} car paths at {elevation:g} m")


def verify_portal(package, iid, one_way):
    paths = list(car_paths(package.read((SC4PATH, PATH_GROUP, iid))))
    expected = {(3, 1)} if one_way else {(3, 1), (1, 3)}
    if {(p.entry, p.exit) for p in paths} != expected or any(
        len(p.points) < 2 or abs(min(point[2] for point in p.points) + 10) > 0.01
        or max(point[2] for point in p.points) <= -10 for p in paths
    ):
        raise ValueError(f"Unexpected Road/OWR portal SC4PATH {iid:08X}")
    print(f"SC4PATH {iid:08X}: {len(paths)} car paths descend to the NAM underground plane")


def verify_crossing(package, iid, expected):
    directions = defaultdict(set)
    for path in car_paths(package.read((SC4PATH, PATH_GROUP, iid))):
        elevations = {round(point[2], 2) for point in path.points}
        if len(elevations) != 1 or not path.points:
            raise ValueError(f"Crossing {iid:08X} includes a path that changes level")
        directions[elevations.pop()].add((path.entry, path.exit))
    if dict(directions) != expected:
        raise ValueError(f"Unexpected topology for grade-separated crossing {iid:08X}: {dict(directions)}")
    print(f"SC4PATH {iid:08X}: independent car paths at {', '.join(f'{z:g}' for z in sorted(expected))} m")


def source_sizes(package, ids):
    sizes = {}
    for iid in ids:
        data = package.read((FSH, GROUP, iid))
        if data[:4] != b"SHPI":
            raise ValueError(f"Invalid NAM FSH {iid:08X}")
        entry, = unpack_from("<I", data, 20)
        sizes[iid] = unpack_from("<HH", data, entry + 4)
    return sizes


def deck_image(style):
    rng = Random(82831)
    image = Image.new("RGBA", (128, 128))
    for y in range(128):
        for x in range(128):
            lateral = abs(x + 0.5 - 64)
            if style == "RHW-4":
                edge = 44
                if lateral >= edge:
                    base = (68, 69, 65)
                elif 36 < lateral < 39 or (lateral < 1.2 and 9 <= y % 64 <= 37):
                    base = (228, 230, 218)
                else:
                    base = (57, 60, 62)
            elif lateral > 38:
                joint = y % 24 in (0, 1) or lateral > 60
                base = (102, 116, 120) if joint else (144, 151, 149)
            elif lateral > 33:
                base = (204, 208, 197) if lateral < 35 else (86, 94, 95)
            elif lateral < 1.5 and (style == "Avenue" or y % 64 in range(16, 47)):
                base = (231, 232, 220)
            else:
                base = (57, 60, 62)
            grain = rng.randrange(-5, 6)
            image.putpixel((x, y), (*(max(0, min(255, value + grain)) for value in base), 255))
    return image


def portal_color(x, z, one_way):
    lateral = abs(x)
    shade = 0.72 + 0.28 * min(1.0, abs(z + 17) / 14)
    noise = 3.5 * sin(91.3 * x + 47.1 * z) + 2.5 * sin(43.7 * x - 49.9 * z)
    if lateral >= 6.1:
        base = (79, 92, 65) if lateral > 6.5 else (112, 118, 106)
    elif lateral >= 4.5:
        joint = (z + 24) % 3.0 < 0.09
        base = (103, 112, 113) if joint else (142, 152, 154)
        if lateral > 5.35 and abs(z + 16) < 0.34:
            base = (207, 225, 218)
    else:
        dash = (z + 24) % 6 < 2.4
        if 3.8 < lateral < 4.0 or (lateral < 0.14 and (dash or not one_way)):
            base = (226, 232, 226)
        else:
            base = (54, 60, 64)
        if -16.4 < z < -15.9:
            base = (135, 145, 149) if lateral > 4.0 else (51, 58, 62)
    return (*(round(value * shade + noise) for value in base), 255)


def portal_atlas(faces, size, one_way):
    width, height = size
    # Render in UV space using world-space procedural asphalt and concrete.
    # NAM source pixels are never read for this paint pass.
    image = Image.new("RGBA", size)
    pixels = image.load()
    for face in faces:
        a, b, c = face
        u0, v0 = a[3] * width, (1 - a[4]) * height
        u1, v1 = b[3] * width, (1 - b[4]) * height
        u2, v2 = c[3] * width, (1 - c[4]) * height
        denominator = (v1 - v2) * (u0 - u2) + (u2 - u1) * (v0 - v2)
        if abs(denominator) < 1e-8:
            continue
        for row in range(max(0, floor(min(v0, v1, v2))), min(height, ceil(max(v0, v1, v2)))):
            for col in range(max(0, floor(min(u0, u1, u2))), min(width, ceil(max(u0, u1, u2)))):
                du, dv = col + 0.5 - u2, row + 0.5 - v2
                wa = ((v1 - v2) * du + (u2 - u1) * dv) / denominator
                wb = ((v2 - v0) * du + (u0 - u2) * dv) / denominator
                wc = 1 - wa - wb
                if min(wa, wb, wc) < -1e-6:
                    continue
                x = wa * a[0] + wb * b[0] + wc * c[0]
                z = wa * a[2] + wb * b[2] + wc * c[2]
                pixels[col, row] = portal_color(x, z, one_way)
    if not image.getbbox():
        raise ValueError("No visible coverage for portal material")
    # Dilation in RGBA provides edge padding for block compression.
    expanded = image.filter(ImageFilter.MaxFilter(3))
    expanded.alpha_composite(image)
    return expanded


def generate(plugins, output):
    files = {}
    for name in SOURCE_PACKAGES:
        candidates = list(plugins.rglob(name))
        if len(candidates) != 1:
            raise ValueError(f"Expected exactly one NAM 50 EU source {name} below Plugins")
        files[name] = candidates[0]
    previews = []
    resources = {}
    with open_package(files[VIADUCT_MODELS]) as viaduct, open_package(files[FLEX]) as flex:
        for index, material in enumerate(DECK_MATERIALS):
            verify_deck(viaduct, 0x5C000000 + index * 0x10000, material, 7.5)
            verify_deck(viaduct, 0x5C030000 + index * 0x10000, material, 15)
            for span in range(6, 10):
                model = 0x5C060200 + index * 0x10000 + span
                if material not in model_materials(flex, model):
                    raise ValueError(f"Unexpected FLEX overpass material on {model:08X}")
        print("S3D: confirmed all 12 L1 FLEX overpass preview model references")
        verify_crossing(viaduct, 0x57001110, {0: {(1, 3), (3, 1)}, 7.5: {(0, 2), (2, 0)}})
        verify_crossing(viaduct, 0x57001120, {0: {(1, 3), (3, 1)}, 15: {(0, 2), (2, 0)}})

    with open_package(files[RHW_MODELS]) as rhw:
        for level in range(1, 5):
            verify_deck(rhw, 0x57030000 + level * 0x100000, RHW_MATERIAL, level * 7.5)
        verify_crossing(rhw, 0x57331A20, {15: {(0, 2), (2, 0)}, 22.5: {(1, 3)}})
        verify_crossing(rhw, 0x57431C30, {22.5: {(2, 0)}, 30: {(1, 3)}})

    with open_package(files[DECKS]) as package:
        source_sizes(package, DECK_MATERIALS)
    for filename, atlas_styles in (
        (BASE_DECKS, zip(DECK_MATERIALS, ("Road", "OWR", "Avenue"), strict=True)),
        (RHW_TEXTURES, [(RHW_MATERIAL, "RHW-4")]),
    ):
        with open_package(files[filename]) as package:
            for material, style in atlas_styles:
                image = deck_image(style)
                previews.append((style, image))
                for iid, size in source_sizes(package, range(material - 4, material + 1)).items():
                    resized = image.resize(size, Image.Resampling.LANCZOS)
                    resources[FSH, GROUP, iid] = as_fsh(resized, mipmaps=4 if iid == RHW_MATERIAL else 0)

    with open_package(files[PORTALS]) as models, open_package(files[PORTAL_TEXTURES]) as textures:
        verify_crossing(models, 0x06701000, {-10: {(0, 2), (2, 0)}, 0: {(1, 3), (3, 1)}})
        verify_crossing(models, 0x06701D50, {-10: {(0, 2), (2, 0)}, 7.5: {(3, 1)}, 15: {(1, 3)}})
        for start, one_way in ((0x53E70000, False), (0x53E71000, True)):
            verify_portal(models, start, one_way)
            atlas_faces = defaultdict(list)
            for material, face in portal_faces(models.read((S3D, MODEL_GROUP, start + 5))):
                atlas_faces[material].append(face)
            if set(atlas_faces) != set(range(start + 0x40, start + 0x44)):
                raise ValueError(f"Unexpected atlas material references on portal {start:08X}")
            for iid, size in source_sizes(textures, atlas_faces).items():
                image = portal_atlas(atlas_faces[iid], size, one_way)
                resources[FSH, GROUP, iid] = as_fsh(image)
                previews.append((f"{'OWR' if one_way else 'Road'} FLUP {(iid & 3) + 1}", image))

    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as temp:
        stage = Path(temp)
        write_package(stage / PACKAGE, resources)
        gallery = Image.new("RGB", (4 * 140, 3 * 155), (37, 44, 47))
        labels = ImageDraw.Draw(gallery)
        for index, (label, image) in enumerate(previews):
            x, y = (index % 4) * 140 + 6, (index // 4) * 155 + 5
            thumbnail = image.copy()
            thumbnail.thumbnail((128, 128), Image.Resampling.LANCZOS)
            gallery.paste(thumbnail, (x, y), thumbnail)
            labels.text((x, y + 130), label, fill=(230, 238, 241))
        gallery.save(stage / "grade-separation-preview.png")
        for name in (PACKAGE, "grade-separation-preview.png"):
            (stage / name).replace(output / name)
    print(f"{len(resources)} original FSH resources written to {PACKAGE}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--nam-plugins", type=Path, required=True)
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    generate(args.nam_plugins, args.output)
