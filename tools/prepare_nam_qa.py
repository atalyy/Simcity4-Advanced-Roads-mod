"""Stage the official NAM 50 RHD road-tool profile in isolated local test data."""
import argparse
from hashlib import file_digest
import os
from pathlib import Path, PurePosixPath
import shutil
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from grade_catalog import SOURCE_PACKAGES

RELEASE_HASH = "1dfd10ec03b5767bcca71201e1a99dc70a457273612afd818b90910a570fdcb9"
JAR_NAME = "NetworkAddonMod_Setup_Version50.jar"
PROFILE_DIR = Path(os.environ["LOCALAPPDATA"]) / "SC4-Advanced-Roads" / "qa-nam"


GRADE_FEATURES = {
    "Road, One-Way Road, and Avenue#": {"Elevated Viaducts"},
    "Subway and FLUPs#": {"Flexible Underpasses (FLUPs)"},
    "RealHighway#": {
        "^Base Features and Network Tool", "RHW Small Networks and Ramps", "RHW FLEXFly",
        "Three-Level Crossings", "Special Intersection Pieces", "RHW Double-Deck Networks",
        "RHW Wider C-Type Networks", "RHW Wider S-Type Networks",
    },
    "^z_Rail (RealRailway)": {"a_RealRailway_Core"},
}


def target_parts(member, grade=False):
    parts = PurePosixPath(member).parts
    if len(parts) < 3 or parts[0] != "installation" or not member.endswith(".dat"):
        return None
    folder, *remainder = parts[1:]
    filename = remainder[-1]
    if folder == "@0=0 NAM Controller_RHD":
        return ("0 NAM Controller_RHD", filename)
    if folder == "@4^1 Core" and ("locale" not in remainder or filename.endswith("_en.dat")):
        return ("1 Core", *remainder)
    if (folder == "@52 Network Features" and len(remainder) >= 3
            and remainder[0] == "Road, One-Way Road, and Avenue#"):
        if remainder[1] in ("^Base Features", "Network Widening Mod and Turn Lanes"):
            return ("2 Network Features", *(item.lstrip("^").rstrip("#") for item in remainder))
    if grade and folder == "@52 Network Features" and len(remainder) >= 3:
        if (remainder[1] in GRADE_FEATURES.get(remainder[0], ())
                and not any(item.startswith("!") or item in {
                    "Viaduct Additions", "Legacy Road Viaduct Puzzle Piece Menu Button Access#"
                } for item in remainder[2:-1])):
            return ("2 Network Features", *(item.lstrip("^").rstrip("#") for item in remainder))
    if folder == "@58 Texture and Drive Side Support":
        if remainder[0] == "@2^z_Common Files":
            return ("8 Texture and Drive Side Support", "z_Common Files", *remainder[1:])
        if remainder[0] == "@1-EU":
            if len(remainder) == 2:
                return ("8 Texture and Drive Side Support", "EU", filename)
            if remainder[1] == "@1=EU_RightSide" and (
                len(remainder) == 3 or remainder[2] == "=EU Maxis Nite"
            ):
                return ("8 Texture and Drive Side Support", "EU", "EU_RightSide",
                        *(item.lstrip("=") for item in remainder[2:]))
    if folder == "@59 Traffic Simulator#" and remainder[0] == "@2=Low (Recommended)":
        return ("9 Traffic Simulator", filename)
    return None


def stage(archive, grade=False):
    with archive.open("rb") as source:
        if file_digest(source, "sha256").hexdigest() != RELEASE_HASH:
            raise ValueError("Expected the exact official NAM 50 GitHub release archive")
    profile = PROFILE_DIR.with_name("qa-grade") if grade else PROFILE_DIR
    plugins = profile / "Plugins"
    nam_dir = plugins / "Network Addon Mod"
    dll = plugins / "NAM.dll"
    if nam_dir.exists() or dll.exists():
        raise ValueError("The QA profile already contains NAM. Use the existing profile or move its NAM files aside.")
    if plugins.exists() and any(plugins.iterdir()):
        raise ValueError("The NAM QA staging operation requires an empty Plugins directory.")
    profile.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=profile) as workspace, ZipFile(archive) as release:
        workspace = Path(workspace)
        stage_plugins = workspace / "Plugins"
        target = stage_plugins / nam_dir.name
        jar = workspace / JAR_NAME
        with release.open(JAR_NAME) as source, jar.open("wb") as dest:
            shutil.copyfileobj(source, dest)
        count = 0
        with ZipFile(jar) as contents:
            for member in contents.namelist():
                parts = target_parts(member, grade)
                if parts is None:
                    continue
                dest = target.joinpath(*parts)
                if not dest.resolve().is_relative_to(target.resolve()) or dest.exists():
                    raise ValueError(f"Unexpected JAR path: {member}")
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(contents.read(member))
                count += 1
        names = ("NetworkAddonMod_Controller.dat", "NetworkWideningMod_AVE-2.dat",
                 "NetworkAddonMod_Traffic_Plugin_Z_Low.dat", "EU_Common_NWM AVE-2.dat")
        if grade:
            names += SOURCE_PACKAGES
        for name in names:
            if len(list(target.rglob(name))) != 1:
                raise ValueError(f"Expected exactly one NAM QA component {name}")
        (stage_plugins / dll.name).write_bytes(release.read(dll.name))
        if plugins.exists() and any(plugins.iterdir()):
            raise ValueError("The NAM QA staging operation requires an empty Plugins directory.")
        if plugins.exists():
            plugins.rmdir()
        stage_plugins.rename(plugins)
    print(f"Staged {count} official NAM DATs and NAM.dll in {plugins}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path)
    cli.add_argument("--grade-separation", action="store_true")
    args = cli.parse_args()
    try:
        stage(args.archive, args.grade_separation)
    except (OSError, ValueError) as error:
        cli.exit(1, f"{error}\n")
