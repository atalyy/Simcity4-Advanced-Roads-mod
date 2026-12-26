"""Inspect plugin conflicts and install the v0.1 original texture overrides."""
import argparse
from hashlib import sha256
from pathlib import Path
import os
import tempfile

from dbpf import FSH, RUL, SC4PATH, PackageError, open_package

PACKAGE = "SC4-Advanced-Roads-v0.1.dat"
NAM_PACKAGE = "SC4-Advanced-Roads-AVE2-v0.1.dat"
AVE2_STRAIGHT_PATH = (SC4PATH, 0x69668828, 0x51010000)
FOLDER = "zzz_SC4-Advanced-Roads"
PLUGIN_SUFFIXES = {".dat", ".sc4lot", ".sc4desc", ".sc4model"}
PRIMARY_CONTROLLER_IDS = {0x10000001, 0x10000002}


def index(path):
    with open_package(path, read_directory=False) as pkg:
        return set(pkg.entries)


def install(args):
    package = args.package.resolve(strict=True)
    if package.name not in (PACKAGE, NAM_PACKAGE):
        raise ValueError(f"Unexpected v0.1 package name: {package.name}")
    expected = index(package)
    if not expected or {t for t, _, _ in expected} != {FSH}:
        raise ValueError("The v0.1 package must contain only FSH resources")
    plugins = args.plugins.resolve()
    destination = plugins / FOLDER / package.name
    digest = sha256(package.read_bytes()).hexdigest()
    if destination.exists() and sha256(destination.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Different file already occupies {destination}; uninstall it before updating")

    controllers = {}
    errors = []
    ave2_path_found = False
    for root in {plugins, args.game_plugins.resolve()}:
        for candidate in sorted(root.rglob("*")):
            if not candidate.is_file() or candidate.resolve() == destination:
                continue
            if candidate.suffix.lower() not in PLUGIN_SUFFIXES:
                continue
            try:
                resources = index(candidate)
            except (OSError, PackageError, ValueError) as exc:
                errors.append(str(exc))
                continue
            ave2_path_found |= AVE2_STRAIGHT_PATH in resources
            overlap = resources & expected
            if overlap:
                example = ", ".join(f"{iid:08X}" for _, _, iid in sorted(overlap)[:3])
                details = f"{candidate}: {len(overlap)} overlapping FSH keys ({example})"
                official_nam_folder = root == plugins and any(
                    "network addon mod" in part.casefold()
                    for part in candidate.relative_to(root).parts[:-1]
                )
                if args.allow_nam_texture_overrides and official_nam_folder:
                    print(f"Explicitly allowed NAM texture overlap: {details}")
                else:
                    errors.append(details)
            for key in resources:
                kind, _, instance = key
                if kind == RUL and instance in PRIMARY_CONTROLLER_IDS:
                    controllers.setdefault(key, []).append(candidate)
    for key, files in controllers.items():
        if len(files) > 1:
            errors.append(f"Multiple providers for controller RUL {key[-1]:08X}: {files}")
    if package.name == NAM_PACKAGE:
        if not ave2_path_found:
            errors.append("NAM Network Widening Mod AVE-2 straight-tile paths are missing.")
        if not controllers:
            errors.append("A NAM RHD network controller is required for the AVE-2 add-on.")
        if not any((root / "NAM.dll").is_file() for root in (plugins, args.game_plugins.resolve())):
            errors.append("NAM 50 requires NAM.dll at the top level of a Plugins directory.")
    if errors:
        raise ValueError("Plugin scan blocked this install:\n" + "\n".join(errors))

    print(f"Controller resource keys detected: {len(controllers)}")
    if args.scan_only:
        print("Scan passed. No files written.")
        return
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists():
        with tempfile.TemporaryDirectory(dir=plugins.parent) as temp:
            staging = Path(temp) / package.name
            staging.write_bytes(package.read_bytes())
            # Windows rename is atomic and fails if another install created the target.
            os.rename(staging, destination)
    print(f"Installed {destination}\nSHA-256 {digest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--plugins", type=Path, required=True)
    parser.add_argument("--game-plugins", type=Path, required=True)
    parser.add_argument("--allow-nam-texture-overrides", action="store_true")
    parser.add_argument("--scan-only", action="store_true")
    try:
        install(parser.parse_args())
    except (ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")
