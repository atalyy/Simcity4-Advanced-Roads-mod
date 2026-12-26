"""Inspect plugin conflicts and install the original texture overrides."""
import argparse
from hashlib import sha256
from pathlib import Path
import os
import tempfile

from dbpf import FSH, RUL, SC4PATH, PackageError, open_package
from grade_catalog import (
    ALLOWED_DONORS, GROUP as GRADE_GROUP, PACKAGE as GRADE_PACKAGE, SOURCE_PACKAGES,
    TEXTURE_IDS, TRAFFIC_SIMULATOR,
)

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
    if package.name not in (PACKAGE, NAM_PACKAGE, GRADE_PACKAGE):
        raise ValueError(f"Unexpected add-on package name: {package.name}")
    grade = package.name == GRADE_PACKAGE
    expected = index(package)
    if not expected or {t for t, _, _ in expected} != {FSH}:
        raise ValueError("Advanced Roads packages must contain only FSH resources")
    if grade and expected != {(FSH, GRADE_GROUP, iid) for iid in TEXTURE_IDS}:
        raise ValueError("Grade Separation must contain exactly its declared FSH keys")
    plugins = args.plugins.resolve()
    destination = plugins / FOLDER / package.name
    digest = sha256(package.read_bytes()).hexdigest()
    if destination.exists() and sha256(destination.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Different file already occupies {destination}; uninstall it before updating")

    controllers = {}
    errors = []
    ave2_path_found = False
    grade_sources = {}
    matched_grade_textures = set()
    righthand_controller = False
    grade_controllers = set()
    simulator_providers = []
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
            official_nam_folder = root == plugins and any(
                "network addon mod" in part.casefold()
                for part in candidate.relative_to(root).parts[:-1]
            )
            if grade and official_nam_folder:
                if candidate.name in SOURCE_PACKAGES:
                    grade_sources.setdefault(candidate.name, []).append(candidate)
                if candidate.name == "NetworkAddonMod_IndividualNetworkRULs_RHD.dat":
                    righthand_controller = True
                if candidate.name == "NetworkAddonMod_Controller.dat":
                    grade_controllers.add(candidate)
            if grade and TRAFFIC_SIMULATOR in resources:
                simulator_providers.append(candidate)
            overlap = resources & expected
            if overlap:
                example = ", ".join(f"{iid:08X}" for _, _, iid in sorted(overlap)[:3])
                details = f"{candidate}: {len(overlap)} overlapping FSH keys ({example})"
                if grade:
                    loads_earlier = candidate.relative_to(root).parts[0].casefold() < FOLDER.casefold()
                    valid_donor = (official_nam_folder and loads_earlier
                                   and {key[2] for key in overlap}.issubset(ALLOWED_DONORS.get(candidate.name, ())))
                    if valid_donor:
                        matched_grade_textures.update(overlap)
                        print(f"Verified Grade Separation donor: {details}")
                    else:
                        errors.append(details)
                elif args.allow_nam_texture_overrides and official_nam_folder:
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
    if grade:
        for name in SOURCE_PACKAGES:
            if len(grade_sources.get(name, ())) != 1:
                errors.append(f"Expected one installed NAM Grade Separation dependency {name}.")
        primary = {path for paths in controllers.values() for path in paths}
        if len(primary) != 1 or primary != grade_controllers or len(controllers) != 2 or not righthand_controller:
            errors.append("Grade Separation requires one NAM 50 RHD controller.")
        if len(simulator_providers) != 1:
            errors.append(f"Expected one installed traffic simulator provider, found {len(simulator_providers)}.")
        if sum((root / "NAM.dll").is_file() for root in {plugins, args.game_plugins.resolve()}) != 1:
            errors.append("Grade Separation requires one NAM.dll at a top-level Plugins directory.")
        if expected - matched_grade_textures:
            errors.append(f"{len(expected - matched_grade_textures)} grade textures have no matching NAM donor.")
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
