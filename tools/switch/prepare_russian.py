#!/usr/bin/env python3
"""Build a separate Russian language pack from the user's localized Quake 4 files."""

import argparse
import re
import zlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile, ZipInfo


def read_table(archive, name):
    matches = [item for item in archive.infolist() if item.filename.lower() == name]
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one {name} in the text pack")
    data = archive.read(matches[0])
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("cp1251")
    if not re.search(r'"#str_\d+"\s+"[^"\r\n]*[А-Яа-яЁё]', text):
        raise ValueError(f"{name} does not look like a Russian string table")
    return text.encode("utf-8")


def entry(name):
    # Match the fixed timestamps and file attributes used by openq4_pak.py.
    info = ZipInfo(name)
    info.create_system = 0
    info.external_attr = 0o644 << 16
    return info


def write_voices(voices, target):
    prefix = "sound/vo_english/"
    clips = {}
    for clip in voices.infolist():
        name = clip.filename.lower()
        if not (name.startswith(prefix) and name.endswith(".ogg")):
            continue
        if (name in clips or "\\" in name or ":" in name
                or any(part in ("", ".", "..") for part in name.split("/"))):
            raise ValueError(f"Duplicate or invalid voice path: {name}")
        clips[name] = clip
    if not clips:
        raise ValueError(f"No Ogg voice files under {prefix}")
    for name in sorted(clips):
        data = voices.read(clips[name])
        # The first Ogg page must contain a Vorbis identification packet.
        if (len(data) < 58 or not data.startswith(b"OggS\x00\x02")
                or data[26:35] != b"\x01\x1e\x01vorbis"):
            raise ValueError(f"Invalid Ogg Vorbis header: {name}")
        target.writestr(entry("sound/vo_russian/" + name[len(prefix):]), data)
    return len(clips)


def convert(text_pack, voice_pack, output):
    # Some localized PC editions put Russian assets in the English slots.
    with ZipFile(text_pack) as source:
        tables = {
            f"strings/russian_{kind}.lang": read_table(source, f"strings/english_{kind}.lang")
            for kind in ("code", "guis", "maps")
        }

    with ZipFile(voice_pack) as voices:
        stream = output.open("xb")  # Never overwrite an input or an existing pack.
        try:
            with stream, ZipFile(stream, "w") as target:
                for name, data in tables.items():
                    target.writestr(entry(name), data, compress_type=ZIP_DEFLATED)
                count = write_voices(voices, target)
        except BaseException:
            output.unlink()
            raise
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text_pack", type=Path, help="PK4 with Russian text under strings/english_*")
    parser.add_argument("voice_pack", type=Path, help="PK4 with Russian speech under sound/vo_english/")
    parser.add_argument("output_dir", type=Path, help="Existing directory for the new PK4")
    args = parser.parse_args()
    output = args.output_dir / "zpak_russian.pk4"
    try:
        count = convert(args.text_pack, args.voice_pack, output)
    except (OSError, ValueError, BadZipFile, RuntimeError, EOFError, zlib.error) as error:
        parser.error(str(error))
    print(f"Wrote {output} with 3 string tables and {count} voice clips.")


if __name__ == "__main__":
    main()
