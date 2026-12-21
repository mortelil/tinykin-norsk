#!/usr/bin/env python3
"""Kontroller lokale Tinykin-pakker uten å pakke ut eller endre arkivene.

Filnavnfiltrering kan avdekke kjente ressurser og uttrekk, men kan ikke
utelukke omdøpt eller innbakt materiale. Krever Python 3.12 eller nyere.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import tarfile
import zipfile

PROJECT = Path(__file__).resolve().parents[1]
FORBIDDEN = re.compile(
    r"(^|/)(game\.dll|i2localization\.dll|resources\.assets|probe\.dll|"
    r".*probe.*\.dll|.*testpatch.*\.(dll|exe)|.*patcher.*\.(dll|exe)|"
    r"assignment-[abc]\.json|i2-source\.json|dialogue-order\.json|"
    r"globalgamemanagers.*|sharedassets.*|level\d+)(/|$)|"
    r"(^|/)(local|streamingassets/aa)/|\.(assets|ress|bundle|unity3d)$",
    re.IGNORECASE,
)
TEXT_SUFFIXES = (".py", ".cs", ".json", ".md", ".txt", ".ini")
PRIVATE_HOME = re.compile(rb"/home/[a-zA-Z0-9_][a-zA-Z0-9_.-]*/")
DOCS = {"LES-MEG.md", "LICENSE"}
PLUGIN_FILES = {f"BepInEx/plugins/TinykinNorsk/{name}"
                for name in ("TinykinNorsk.dll", "build.txt", "nb.tsv")}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    with path.open("rb") as stream:
        return stream_sha(stream)


def stream_sha(stream):
    h = hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        h.update(block)
    return h.hexdigest()


def check_name(name, errors, location):
    # Reject traversal and absolute paths in archive members as well.
    p = PurePosixPath(name)
    if p.is_absolute() or ".." in p.parts or "\\" in name:
        errors.append(f"{location}: utrygt medlemsnavn {name}")
    if FORBIDDEN.search(name):
        errors.append(f"{location}: forbudt filnavn {name}")


def audit(project):
    errors = []
    result = {"scope": str(project), "checks": {}, "errors": errors,
              "limitations": ["Filnavnkontroll kan ikke utelukke omdøpt eller innbakt materiale."]}
    bundle = project / "installer/bundle"
    manifest = json.loads((bundle / "game.json").read_text(encoding="utf-8"))
    files = manifest["files"]
    translations = {n for n, m in files.items() if m["kind"] == "translation"}
    if translations != PLUGIN_FILES:
        errors.append("bundle: oversettelsesfilene avviker fra de tre forventede pluginfilene")
    payload_dir = manifest.get("payload_dir", "payload")
    payload = bundle / payload_dir
    actual = {p.relative_to(payload).as_posix(): file_sha(p)
              for p in payload.rglob("*") if p.is_file()}
    for name in set(files) - set(actual):
        errors.append(f"bundle: mangler {name}")
    for name in set(actual) - set(files):
        errors.append(f"bundle: uventet payload {name}")
    for name in set(actual) & set(files):
        if actual[name] != files[name]["sha256"]:
            errors.append(f"bundle: feil kontrollsum {name}")
    for path in bundle.rglob("*"):
        if path.is_file():
            check_name(path.relative_to(bundle).as_posix(), errors, "bundle")
    result["checks"]["bundle"] = {"manifest_files": len(files), "payload_files": len(actual),
                                    "translation_files": sorted(translations)}

    dist = project / "dist"
    sums = {}
    for line in (dist / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(r"([0-9a-fA-F]{64})\s+\*?(.+)", line)
        if not match or Path(match[2]).name != match[2] or match[2] in sums:
            errors.append(f"SHA256SUMS: ugyldig eller duplisert linje {line}")
            continue
        sums[match[2]] = match[1].lower()
    archives = {p.name for p in dist.iterdir() if p.is_file() and p.name != "SHA256SUMS.txt"}
    if archives != set(sums):
        errors.append(f"SHA256SUMS: avvik i filsett {sorted(archives ^ set(sums))}")
    for name in archives & set(sums):
        if file_sha(dist / name) != sums[name]:
            errors.append(f"SHA256SUMS: feil kontrollsum {name}")
    result["checks"]["dist_sha256"] = {"files": len(archives)}

    for name in sorted(archives):
        path = dist / name
        if name.endswith("-kun-oversettelsen.zip"):
            with zipfile.ZipFile(path) as archive:
                members = [i.filename for i in archive.infolist() if not i.is_dir()]
                for member in members:
                    check_name(member, errors, name)
                if len(members) != len(set(members)) or set(members) != translations | DOCS:
                    errors.append(f"{name}: uventet eller manglende innhold")
                for member in translations & set(members):
                    if sha(archive.read(member)) != files[member]["sha256"]:
                        errors.append(f"{name}: feil kontrollsum {member}")
                result["checks"]["language_zip"] = {"members": len(members)}
        elif name.endswith(".tar.gz"):
            # Read each member once, without extracting files to disk.
            hashes = {}
            embedded = []
            with tarfile.open(path, "r|gz") as archive:
                for member in archive:
                    check_name(member.name, errors, name)
                    if not member.isfile():
                        continue
                    if member.name.endswith("/bundle/game.json"):
                        embedded.append((member.name, json.load(archive.extractfile(member))))
                    elif "/bundle/" + payload_dir + "/" in member.name:
                        hashes[member.name] = stream_sha(archive.extractfile(member))
            if len(embedded) != 1:
                errors.append(f"{name}: forventet ett innebygd manifest")
            else:
                manifest_name, tar_manifest = embedded[0]
                if tar_manifest != manifest:
                    errors.append(f"{name}: innebygd manifest avviker")
                prefix = manifest_name.removesuffix("game.json") + payload_dir + "/"
                expected = {prefix + n: m["sha256"] for n, m in files.items()}
                for member, digest in expected.items():
                    if hashes.get(member) != digest:
                        errors.append(f"{name}: manglende/feil payload {member}")
                if set(hashes) != set(expected):
                    errors.append(f"{name}: uventede filer i innebygd bundle")
            result["checks"]["gui_tar"] = {"manifests": len(embedded), "bundle_files": len(hashes)}
        elif name.endswith("-windows-x64.zip"):
            with zipfile.ZipFile(path) as archive:
                members = [i.filename for i in archive.infolist() if not i.is_dir()]
                for member in members:
                    check_name(member, errors, name)
                manifests = [n for n in members if n.endswith("/bundle/game.json")]
                if len(manifests) != 1:
                    errors.append(f"{name}: forventet ett innebygd manifest")
                else:
                    manifest_name = manifests[0]
                    if json.loads(archive.read(manifest_name)) != manifest:
                        errors.append(f"{name}: innebygd manifest avviker")
                    prefix = manifest_name.removesuffix("game.json") + payload_dir + "/"
                    expected = {prefix + n: m["sha256"] for n, m in files.items()}
                    actual_members = {n for n in members if n.startswith(prefix)}
                    if actual_members != set(expected):
                        errors.append(f"{name}: avvik i innebygd payload")
                    for member, digest in expected.items():
                        if member not in actual_members or sha(archive.read(member)) != digest:
                            errors.append(f"{name}: manglende/feil payload {member}")
                result["checks"]["gui_zip"] = {"manifests": len(manifests)}
        elif name.endswith("-gui-kilder.zip"):
            with zipfile.ZipFile(path) as archive:
                members = [i.filename for i in archive.infolist() if not i.is_dir()]
                for member in members:
                    check_name(member, errors, name)
                    if member.endswith(TEXT_SUFFIXES):
                        if PRIVATE_HOME.search(archive.read(member)):
                            errors.append(f"{name}: lokal hjemmekatalogsti i {member}")
                    elif member.endswith(".tar.gz"):
                        # Upstream source archives remain packed in the source zip.
                        with archive.open(member) as stream:
                            with tarfile.open(fileobj=stream, mode="r|gz") as nested:
                                for item in nested:
                                    check_name(item.name, errors, f"{name}/{member}")
                result["checks"]["gui_sources"] = {"members": len(members)}
        else:
            errors.append(f"dist: ukjent arkivtype {name}")
    if not ({"gui_tar", "gui_zip"} & result["checks"].keys()):
        errors.append("dist: mangler native installatør")
    for required in ("language_zip", "gui_sources"):
        if required not in result["checks"]:
            errors.append(f"dist: mangler {required}")
    result["ok"] = not errors
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=PROJECT)
    parser.add_argument("--output", type=Path, help="Skriv også rapporten til denne filen")
    args = parser.parse_args()
    try:
        result = audit(args.project.resolve())
    except (OSError, ValueError, KeyError, tarfile.TarError, zipfile.BadZipFile) as exc:
        result = {"ok": False, "errors": [str(exc)]}
    report = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    print(report, end="")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
