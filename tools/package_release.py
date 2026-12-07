"""Seal, verify, and package the public yskill runtime (standard library only)."""
import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def runtime_files(root):
    files = [root / "SKILL.md"]
    for name in ("agents", "references", "scripts"):
        for path in sorted((root / name).rglob("*")):
            if path.is_symlink() or any(p.startswith(".") or p == "__pycache__" for p in path.relative_to(root).parts):
                raise ValueError(f"Unexpected runtime path: {path}")
            if path.is_file():
                if path.suffix not in {".yaml", ".md", ".json", ".tsv", ".py", ".jpg", ".png", ".webp"}:
                    raise ValueError(f"Unexpected runtime file: {path}")
                files.append(path)
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(files)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--tag", help="Require a tag matching the skill version, e.g. v1.0.0")
    parser.add_argument("--seal", action="store_true", help="Write manifest.json for this version")
    parser.add_argument("--output", type=Path, help="Write yskill.zip and yskill.zip.sha256 here")
    args = parser.parse_args()
    files = runtime_files(args.root)
    header = files["SKILL.md"].decode().split("---", 2)[1]
    version = re.search(r'^  version: "(\d+\.\d+\.\d+)"$', header, re.M)[1]
    if args.tag and args.tag != "v" + version:
        parser.error("Tag differs from the version in SKILL.md")
    manifest = {"name": "yskill", "version": version, "files": {k: digest(v) for k, v in files.items()}}
    data = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode()
    path = args.root / "manifest.json"
    if args.seal:
        path.write_bytes(data)
    if path.read_bytes() != data:
        parser.exit(1, "Runtime differs from manifest.json\n")
    if args.output:
        args.output.mkdir(parents=True, exist_ok=True)
        archive = args.output / "yskill.zip"
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_STORED) as target:
            for name, content in sorted({**files, "manifest.json": data}.items()):
                info = zipfile.ZipInfo("yskill/" + name, (1980, 1, 1, 0, 0, 0))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                target.writestr(info, content)
        checksum = digest(archive.read_bytes()) + "  yskill.zip\n"
        (args.output / "yskill.zip.sha256").write_text(checksum, encoding="ascii")
        print(checksum.rstrip())
    print(f"yskill {version}, {len(files)} runtime files verified")


if __name__ == "__main__":
    main()
