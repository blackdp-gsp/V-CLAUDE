#!/usr/bin/env python3
"""Safely join and extract the V-CLAUDE GOD-OS BETA release.

Usage:
    python3 extract_vclaude.py                 # uses this folder, extracts to ./V-CLAUDE-GodOS
    python3 extract_vclaude.py --dest C:\\Apps  # choose the destination folder
    python3 extract_vclaude.py --force         # replace an existing V-CLAUDE-GodOS folder

What it does:
  1. Checks each part against SHA256SUMS.txt (if present).
  2. Joins the parts into one zip, checks the whole-zip checksum.
  3. Extracts entry by entry. It refuses absolute paths, '..' paths, drive letters,
     symbolic links, and anything that would land outside the destination.
  4. Stops if the archive is too large or has too many entries.
Needs only Python 3.9+ (standard library).
"""
import argparse, hashlib, os, shutil, stat, sys, tempfile, zipfile
from pathlib import Path

PART_GLOB = "V-CLAUDE-GodOS-*.zip.part*"
FOLDER_NAME = "V-CLAUDE-GodOS"
MAX_TOTAL_BYTES = 3 * 1024 ** 3      # 3 GB uncompressed
MAX_ENTRIES = 50_000


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_sums(folder: Path) -> dict:
    sums = {}
    f = folder / "SHA256SUMS.txt"
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if len(parts) == 2:
                sums[parts[1].lstrip("*")] = parts[0].lower()
            elif line.startswith("whole zip:"):
                sums["__whole__"] = line.split(":", 1)[1].split()[0].lower()
    return sums


def join_parts(folder: Path, sums: dict, out_zip: Path) -> None:
    parts = sorted(folder.glob(PART_GLOB))
    if not parts:
        sys.exit("No release parts found next to this script.")
    print(f"Found {len(parts)} parts. Checking each one...")
    for p in parts:
        expected = sums.get(p.name)
        if expected and sha256_of(p) != expected:
            sys.exit(f"CHECKSUM MISMATCH on {p.name}. Download it again.")
    with open(out_zip, "wb") as out:
        for p in parts:
            with open(p, "rb") as src:
                shutil.copyfileobj(src, out, 1024 * 1024)
    print("Parts joined.")


def is_link(info: zipfile.ZipInfo) -> bool:
    mode = info.external_attr >> 16
    return stat.S_ISLNK(mode)


def safe_target(dest: Path, name: str) -> Path:
    if not name or name.startswith(("/", "\\")) or ":" in name.split("/")[0]:
        raise ValueError(f"absolute or drive path: {name!r}")
    parts = name.replace("\\", "/").split("/")
    if any(part == ".." for part in parts):
        raise ValueError(f"parent-directory path: {name!r}")
    target = (dest / Path(*[p for p in parts if p not in ("", ".")])).resolve()
    dest_resolved = dest.resolve()
    if target != dest_resolved and dest_resolved not in target.parents:
        raise ValueError(f"path escapes destination: {name!r}")
    return target


def extract_safely(zip_path: Path, dest: Path) -> int:
    with zipfile.ZipFile(zip_path) as zf:
        bad = zf.testzip()
        if bad:
            sys.exit(f"Archive is damaged at entry: {bad}")
        infos = zf.infolist()
        if len(infos) > MAX_ENTRIES:
            sys.exit(f"Too many entries ({len(infos)}). Refusing to extract.")
        total = sum(i.file_size for i in infos)
        if total > MAX_TOTAL_BYTES:
            sys.exit(f"Archive is too large when extracted ({total} bytes). Refusing.")
        dest.mkdir(parents=True, exist_ok=True)
        for info in infos:
            if is_link(info):
                sys.exit(f"Refusing symbolic link entry: {info.filename}")
            target = safe_target(dest, info.filename)
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info) as src, open(target, "wb") as out:
                shutil.copyfileobj(src, out, 1024 * 1024)
        return len(infos)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dest", default=None, help="folder to extract into (default: this folder)")
    ap.add_argument("--force", action="store_true", help="replace an existing V-CLAUDE-GodOS folder")
    args = ap.parse_args()

    here = Path(__file__).resolve().parent
    base = Path(args.dest).expanduser().resolve() if args.dest else here
    target_dir = base / FOLDER_NAME
    if target_dir.exists() and not args.force:
        sys.exit(f"{target_dir} already exists. Use --force to replace it, or --dest to choose another folder.")

    sums = load_sums(here)
    parts_size = sum(p.stat().st_size for p in here.glob(PART_GLOB))
    base.mkdir(parents=True, exist_ok=True)
    free = shutil.disk_usage(base).free
    needed = parts_size * 3  # joined zip + extracted files + margin
    if free < needed:
        sys.exit(f"Not enough free space in {base}: need about {needed // 2**20} MB, have {free // 2**20} MB. Choose another --dest.")
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        joined = Path(tmp) / "V-CLAUDE-GodOS.zip"
        join_parts(here, sums, joined)
        whole = sums.get("__whole__")
        if whole and sha256_of(joined) != whole:
            sys.exit("CHECKSUM MISMATCH on the joined zip. Download the parts again.")
        if target_dir.exists():
            shutil.rmtree(target_dir)
        count = extract_safely(joined, base)
    print(f"Extracted {count} entries to {target_dir}")
    print("Start the app: python3 V-CLAUDE-GodOS/\"main(app).py\"   (desktop window)")
    print("   or:         python3 V-CLAUDE-GodOS/\"main(web).py\"   (browser at http://127.0.0.1:3500)")
    print("Sign-in password: admin")


if __name__ == "__main__":
    main()
