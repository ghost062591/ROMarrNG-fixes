"""Prepare isolated patch trials and check local games for a retro game night."""

import argparse
import hashlib
import json
import re
from pathlib import Path, PureWindowsPath

from .dat import parse_dat
from .patches import MAX_PATCH_BYTES, MAX_ROM_BYTES, PatchError, apply_patch


MAX_REFERENCES = 4096
MAX_DAT_BYTES = 64 * 1024 * 1024


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path, limit=1024 * 1024):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > limit:
        raise ValueError(f"Missing or too large: {path.name}")
    with path.open("rb") as src:
        data = src.read(limit + 1)
    if len(data) > limit:
        raise ValueError("File changed during read")
    return data


def document(path):
    value = json.loads(read(path))
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object")
    return value


def trial(
    rom, patches, versions, destination, core, save=None, recipe=None, previous=None
):
    if (
        not core.strip()
        or len(patches) != len(versions)
        or not all(v.strip() for v in versions)
    ):
        raise ValueError("Supply the core version and one version per patch")
    data = read(rom, MAX_ROM_BYTES)
    record = {"base": digest(data), "steps": []}
    if recipe is not None and (
        recipe["base"] != record["base"] or len(recipe["steps"]) != len(patches)
    ):
        raise ValueError("Wrong base or patch count")
    for index, (src, version) in enumerate(zip(patches, versions)):
        patch = read(src, MAX_PATCH_BYTES)
        step = {"input": digest(data), "patch": digest(patch), "version": version}
        if recipe is not None and any(
            recipe["steps"][index][k] != v for k, v in step.items()
        ):
            raise ValueError(f"Step {index + 1} input, patch or version changed")
        try:
            data, step["format"] = apply_patch(data, patch)
        except PatchError as err:
            raise ValueError(f"Step {index + 1}: {err}") from err
        step["output"] = digest(data)
        if recipe is not None and recipe["steps"][index] != step:
            raise ValueError(f"Step {index + 1} output or format changed")
        record["steps"].append(step)
    record["result"] = digest(data)
    if recipe is not None and recipe != record:
        raise ValueError("Final recipe mismatch")
    baseline = {
        "core": core,
        "rom": record["result"],
        "saveType": save.suffix if save else None,
    }
    differences = [
        k for k, v in baseline.items() if previous is None or previous.get(k) != v
    ]
    snapshot = read(save, 128 * 1024 * 1024) if save else None
    destination.mkdir(mode=0o700)
    game = destination / ("trial" + rom.suffix)
    (destination / "saves").mkdir()
    (destination / "states").mkdir()
    with game.open("xb") as out:
        out.write(data)
    if snapshot is not None:
        with (destination / "saves" / ("trial" + save.suffix)).open("xb") as out:
            out.write(snapshot)
    for name, value in [("recipe", record), ("setup", baseline)]:
        with (destination / (name + ".json")).open("x") as out:
            json.dump(value, out, indent=2)
    return {
        "setup": baseline,
        "changedOrUnknown": differences,
        "gameplay": "untested",
        "next": "Set emulator save and state paths to the new trial folders before launching.",
    }


def verify(root, entry, firmware, core):
    """Walk actual playlist and cue references, including case on FAT volumes."""
    root = root.resolve(strict=True)
    visited = set()
    problems = []
    discs = []

    remaining = MAX_REFERENCES
    playlist_bytes = 16 * 1024 * 1024

    def check(relative, parents=()):
        nonlocal remaining, playlist_bytes
        remaining -= 1
        if remaining < 0:
            raise ValueError("Too many playlist references")
        if (
            relative.anchor
            or PureWindowsPath(relative).anchor
            or ":" in str(relative)
            or len(relative.parts) > 64
            or ".." in relative.parts
            or not relative.parts
            or len(parents) > 8
        ):
            problems.append(f"Invalid reference {relative}")
            return
        if relative in parents:
            problems.append(f"Playlist cycle at {relative}")
            return
        if relative in visited:
            return
        visited.add(relative)
        path = root
        for part in relative.parts:
            if not path.is_dir() or not any(x.name == part for x in path.iterdir()):
                problems.append(f"Missing or wrong case: {relative}")
                return
            path = path / part
            if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
                problems.append(f"Symbolic link: {relative}")
                return
        if not path.is_file() or not path.stat().st_size:
            problems.append(f"Empty or missing: {relative}")
            return
        ext = path.suffix.lower()
        if ext not in (".cue", ".m3u", ".m3u8"):
            return
        body = read(path, min(1024 * 1024, playlist_bytes))
        playlist_bytes -= len(body)
        lines = body.decode("utf-8-sig").splitlines()
        refs = []
        for line in lines:
            if ext == ".cue":
                match = re.match(
                    r'^\s*FILE\s+(?:"([^"]+)"|(\S+))\s+\S+', line, re.IGNORECASE
                )
                if match:
                    refs.append(match[1] or match[2])
                elif re.match(r"^\s*FILE\b", line, re.IGNORECASE):
                    problems.append(f"Invalid CUE line in {relative}")
            elif line.strip() and not line.strip().startswith("#"):
                refs.append(line.strip())
            if len(refs) > remaining:
                raise ValueError("Too many playlist references")
        if not refs:
            problems.append(f"No tracks in {relative}")
        if ext != ".cue":
            discs.extend(refs)
            if len(set(refs)) != len(refs):
                problems.append(f"Duplicate disc in {relative}")
            numbers = [
                int(m[1])
                for r in refs
                if (m := re.search(r"(?:disc|disk)\s*(\d+)", r, re.IGNORECASE))
            ]
            if numbers and numbers != list(range(1, len(numbers) + 1)):
                problems.append(f"Check disc order in {relative}")
        for ref in refs:
            ref = Path(ref.replace("\\", "/"))
            if ref.anchor or PureWindowsPath(ref).anchor:
                problems.append(f"Invalid reference {ref}")
                continue
            check(relative.parent / ref, parents + (relative,))

    for item in [entry, *firmware]:
        check(item)
    if not core:
        problems.append("No emulator mapping supplied")
    else:
        check(core)
    return {
        "filesChecked": len(visited),
        "discOrder": discs,
        "problems": problems,
        "launch": "untested",
    }


def retain(dat, pins, regions, languages):
    chosen = dat.one_game_one_rom(regions, languages)
    names = {dat.games.summary(i).name for i in dat.games.entries()}
    extras = {}
    for title, reasons in pins.items():
        if (
            not isinstance(reasons, list)
            or not reasons
            or not all(
                r in {"save", "achievement", "translation", "netplay"} for r in reasons
            )
        ):
            raise ValueError("Expected one or more use cases per title")
        if title in names and title not in chosen:
            extras[title] = reasons
    return {
        "keep": sorted(set(chosen) | set(extras)),
        "wouldBreak": extras,
        "unknown": sorted(set(pins) - names),
    }


def challenge(rom, core, title, start, settings, rule, minutes, seats, invite=None):
    if (
        not all(t.strip() for t in (core, title, start, settings, rule))
        or not 1 <= minutes <= 1440
        or not 1 <= seats <= 99
    ):
        raise ValueError("Invalid challenge")
    record = {
        "schema": "ng-retro-v1",
        "sha256": digest(read(rom, MAX_ROM_BYTES)),
        "core": core,
        "title": title,
        "start": start,
        "settings": settings,
        "rule": rule,
        "minutes": minutes,
        "seats": seats,
    }
    if invite is not None:
        mismatch = [
            key
            for key, value in record.items()
            if type(invite.get(key)) is not type(value) or invite[key] != value
        ]
        mismatch.extend(sorted(invite.keys() - record.keys()))
        if mismatch:
            return {"mismatch": mismatch, "compatible": False}
    return {
        "invite": record,
        "evening": {
            "schema": "ng-evening-v1",
            "kind": "retro",
            "title": title,
            "build": record["sha256"],
            "mode": "couch",
            "installed": True,
            "minutes": minutes,
            "setup": 0,
            "seats": seats,
            "min": 1,
        },
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="action", required=True)
    p = sub.add_parser("trial")
    p.add_argument("rom", type=Path)
    p.add_argument("destination", type=Path)
    p.add_argument("--patch", action="append", type=Path, default=[])
    p.add_argument("--version", action="append", default=[])
    p.add_argument("--core", required=True)
    for k in ["save", "recipe", "previous"]:
        p.add_argument("--" + k, type=Path)
    p = sub.add_parser("check")
    p.add_argument("root", type=Path)
    p.add_argument("entry", type=Path)
    p.add_argument("--firmware", action="append", type=Path, default=[])
    p.add_argument("--core", type=Path)
    p = sub.add_parser("retain")
    p.add_argument("dat", type=Path)
    p.add_argument("pins", type=Path)
    for k in ["region", "language"]:
        p.add_argument("--" + k, action="append", default=[])
    p = sub.add_parser("challenge")
    p.add_argument("rom", type=Path)
    for k in ["core", "title", "settings", "start", "rule"]:
        p.add_argument("--" + k, required=True)
    for k in ["minutes", "seats"]:
        p.add_argument("--" + k, type=int, required=True)
    p.add_argument("--invite", type=Path)
    a = cli.parse_args()
    try:
        if a.action == "trial":
            result = trial(
                a.rom,
                a.patch,
                a.version,
                a.destination,
                a.core,
                a.save,
                a.recipe and document(a.recipe),
                a.previous and document(a.previous),
            )
        elif a.action == "check":
            result = verify(a.root, a.entry, a.firmware, a.core)
        elif a.action == "retain":
            result = retain(
                parse_dat(read(a.dat, MAX_DAT_BYTES).decode("utf8")),
                document(a.pins),
                a.region,
                a.language,
            )
        else:
            result = challenge(
                a.rom,
                a.core,
                a.title,
                a.start,
                a.settings,
                a.rule,
                a.minutes,
                a.seats,
                a.invite and document(a.invite),
            )
    except (
        RecursionError,
        OSError,
        ValueError,
        KeyError,
        TypeError,
        IndexError,
        AttributeError,
    ) as exc:
        cli.error(str(exc))
    print(json.dumps(result, indent=2))
    if result.get("problems") or result.get("compatible") is False:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
