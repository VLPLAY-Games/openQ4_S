#!/usr/bin/env python3
"""Check a local Switch openQ4 folder before copying it to the SD card."""

import argparse
import json
import re
import struct
import sys
import zlib
from pathlib import Path
from zipfile import BadZipFile, ZipFile


PACK_TABLE = Path(__file__).resolve().parents[1] / "build" / "content_packs.json"
MANIFEST_FIELDS = ("name", "version", "releaseDate", "website", "author", "requiredopenQ4Version")


def nro_version(path):
    # NRO0 -> optional ASET header -> NACP DisplayVersion (Switchbrew NRO0 and NACP).
    with path.open("rb") as file:
        header = file.read(32)
        if len(header) != 32 or header[16:20] != b"NRO0":
            raise ValueError("invalid NRO header")
        size = struct.unpack_from("<I", header, 0x18)[0]
        if not 32 <= size <= path.stat().st_size:
            raise ValueError("invalid NRO size or incomplete copy")
        file.seek(size)
        assets = file.read(56)
        if len(assets) < 56 or assets[:4] != b"ASET":
            return None
        offset, length = struct.unpack_from("<QQ", assets, 0x18)
        if length < 0x3070 or size + offset + length > path.stat().st_size:
            return None
        file.seek(size + offset + 0x3060)
        return file.read(16).split(b"\0", 1)[0].decode("ascii", "replace")


def check_manifest(path, version):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("expected a JSON object")
    for field in MANIFEST_FIELDS:
        if not isinstance(data.get(field), str) or not data[field].strip():
            raise ValueError(f"missing or invalid field {field}")
    required = data["requiredopenQ4Version"].strip()
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", required):
        raise ValueError("invalid requiredopenQ4Version, use the generated mod.json")
    if version and tuple(map(int, required.split("."))) > tuple(map(int, version.split("."))):
        raise ValueError(f"requires openQ4 {required} or newer, found {version}")


def check_pack(path, required, full):
    with ZipFile(path) as archive:
        names = {item.filename.lower() for item in archive.infolist() if not item.is_dir()}
        if not names:
            raise ValueError("empty pack")
        for name in required:
            if name.lower() not in names:
                raise ValueError(f"missing entry {name}")
        if full:
            bad = archive.testzip()
            if bad is not None:
                raise ValueError(f"CRC or ZIP error in {bad}")
        return any(name.startswith("sound/vo_") and name.endswith(".ogg") for name in names)


def check(root, full=False):
    errors, warnings = [], []
    runtime, retail = root / "baseoq4", root / "q4base"
    version = None
    try:
        display = nro_version(root / "openQ4.nro")
        if display and re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", display):
            version = display
        else:
            warnings.append("Cannot compare versions, missing numeric NRO display version.")
    except (OSError, ValueError) as error:
        errors.append(f"openQ4.nro: {error}")

    try:
        check_manifest(runtime / "mod.json", version)
    except (OSError, ValueError) as error:
        errors.append(f"baseoq4/mod.json: {error}. Copy it from the matching build-host/baseoq4/.")

    # Mirror the required retail baseline in src/framework/FileSystem.cpp.
    # Patch and expansion packs are optional. Runtime packs follow Meson's table.
    required = {retail / f"pak{i:03}.pk4": [] for i in range(1, 23)}
    for pack in json.loads(PACK_TABLE.read_text(encoding="utf-8"))["packs"]:
        required[runtime / pack["name"]] = pack.get("required_files", [])

    has_voice = False
    for folder in (runtime, retail):
        if not folder.is_dir():
            errors.append(f"Missing directory {folder.name}/")
            continue
        found = {p.name.lower(): p for p in folder.iterdir() if p.suffix.lower() == ".pk4"}
        for path in required:
            if path.parent == folder and path.name not in found:
                errors.append(f"Missing {folder.name}/{path.name}")
        for name, path in sorted(found.items()):
            other = retail if folder == runtime else runtime
            if other / name in required:
                errors.append(f"{folder.name}/{name} belongs in {other.name}/")
            try:
                voice = check_pack(path, required.get(folder / name, []), full)
                if folder == retail and re.fullmatch(r"zpak_[a-z]+\.pk4", name) and voice:
                    has_voice = True
            except (OSError, ValueError, RuntimeError, BadZipFile, EOFError, zlib.error) as error:
                errors.append(f"{folder.name}/{name}: {error}")
    if not has_voice:
        warnings.append("No base dialogue pack found. Numbered zpak patches alone lack campaign voices.")
    return errors, warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Local openQ4 directory containing openQ4.nro")
    parser.add_argument("--full", action="store_true", help="Also read every PK4 entry and check its CRC")
    args = parser.parse_args()
    try:
        errors, warnings = check(args.folder, args.full)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    for warning in warnings:
        print(f"Warning: {warning}", file=sys.stderr)
    for error in errors:
        print(f"Error: {error}", file=sys.stderr)
    if errors:
        return 1
    print("Layout checks passed. The game still verifies its own pack checksums at startup.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
