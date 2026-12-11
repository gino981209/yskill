#!/usr/bin/env python3
"""只读查询本集群公开的模块、yskit 模板、Python 环境和官网指南。"""
import argparse
import csv
import json
import re
import sys
from email.parser import BytesHeaderParser
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
MODULES = Path("/public/modulefiles")
TEMPLATES = Path("/public/slurm_scripts")
ENVS = Path("/public/toolkit/miniconda3/envs")
ALIASES = {"quantum espresso": "qe", "quantum-espresso": "qe", "ms": "materials-studio",
           "materials studio": "materials-studio", "deepmd": "deepmd-kit", "multiwfn": "multiwfn_nogui",
           "gmx": "gromacs", "g16": "gaussian", "vtst": "vtstscripts", "raspalib": "raspa3"}
CP_VASP_NAMES = {"cp-vasp", "cpvasp", "cp vasp"}


def count(value):
    value = int(value)
    if value < 1:
        raise argparse.ArgumentTypeError("数量应大于零")
    return value


def directories(root):
    return {p.name: p for p in sorted(root.iterdir()) if p.is_dir() and not p.name.startswith(".")}


def modules(folder):
    for p in sorted(folder.rglob("*")):
        rel = p.relative_to(folder.parent)
        if any(part.startswith(".") for part in rel.parts) or not p.is_file():
            continue
        if p.suffix == ".lua":
            yield str(rel.with_suffix(""))
        else:
            with p.open("rb") as handle:
                if handle.read(8).startswith(b"#%Module"):
                    yield str(rel)


def show_limited(values, limit):
    for val in values[:limit]:
        print(" ", val)
    if len(values) > limit:
        print(f"  共 {len(values)} 项。可用 --match 筛选或增大 --limit。")


def software(args):
    groups = {key: directories(MODULES / key) for key in ("apps", "dev-tools")}
    templates = {t: directories(TEMPLATES / (t + "_user")) for t in ("hs", "tc")}
    families = set().union(*groups.values(), *templates.values(), {"yskit"})
    if not args.family:
        for key, group in groups.items():
            print(f"{key}（{len(group)} 个模块目录）", "、".join(group))
        extra = sorted(families.difference(*groups.values()))
        print("其他入口", "、".join(extra))
        return
    raw = args.family.casefold()
    cp_vasp = raw in CP_VASP_NAMES
    family = "vasp" if cp_vasp else ALIASES.get(raw, raw)
    if family not in families:
        raise SystemExit("未找到该公共软件入口。Python 库可用 env 包名查询，功能可用 docs 关键词查询。")
    terms = (args.match.casefold(), "cpvasp") if cp_vasp else (args.match.casefold(),)
    modnames = [name for group in groups.values() if family in group
                for name in modules(group[family]) if all(term in name.casefold() for term in terms)]
    def legacy_deepmd(name):
        return "3.2.0-offline" in name or "deepmd-3.2.0-plumed-2.9.4" in name

    modnames.sort(key=legacy_deepmd)
    print(f"{family} 的匹配模块（{len(modnames)}）")
    show_limited(modnames, args.limit)
    if family in {"deepmd-kit", "lammps"} and any("3.2.0" in name for name in modnames):
        print("  DeePMD 3.2.0 离线版计划删除，日期待定。新作业用 deepmd-kit/3.2.0 或名称含 deepmd-3.2.0-source 的 LAMMPS。")
    if family == "gaussian":
        print("  Gaussian 通过 yskit → Gaussian → 安装到个人目录，然后使用个人 CPU 提交脚本。")
    if family == "yskit":
        print("  登录后执行 yskit 或 yskit status。")
    sys.dont_write_bytecode = True
    sys.path.insert(0, "/public/toolkit/yskit")
    from yskit import slurm_scripts
    for tier in ([args.user_type] if args.user_type else ["hs", "tc"]):
        group = templates[tier]
        paths = slurm_scripts(group[family]) if family in group else []
        result = []
        for p in paths:
            if not all(term in str(p.relative_to(TEMPLATES)).casefold() for term in terms):
                continue
            body = p.read_text(encoding="utf-8", errors="replace")
            partition = re.search(r"^\s*#SBATCH\s+(?:--partition[=\s]+|-p\s*)([^\s#]+)", body, re.M)
            result.append(f"{partition[1] if partition else '见脚本'}  {p}")
        result.sort(key=legacy_deepmd)
        print(f"{'核时用户' if tier == 'hs' else '套餐用户'}匹配模板（{len(result)}）")
        show_limited(result, args.limit)
        if not result:
            print("  当前筛选没有匹配模板。确认筛选条件及账号权限后再选择提交方式。")


def docs(args):
    terms = [s.casefold() for s in args.terms]
    with (SITE / "references/guide-index.tsv").open(encoding="utf-8", newline="") as src:
        found = []
        for row in csv.DictReader(src, delimiter="\t"):
            slug, title, topic, summary = [row[k].casefold() for k in ("slug", "title", "topic", "summary")]
            fields = (slug, title, topic, summary)
            if not all(any(term in field for field in fields) for term in terms):
                continue
            score = sum(20 * (term == slug) + 5 * (term in title) + 3 * (term in slug)
                        + (term in topic) for term in terms)
            found.append((-score, len(title), row["slug"], row["title"]))
    for _, _, slug, title in sorted(found)[:args.limit]:
        print(f"{title}  https://yuansuan.top/docs/{slug}/")
    print(f"共匹配 {len(found)} 篇。" if found else "未在标题、专题、摘要或网址中找到，请改用软件名或更短的关键词。")


def canonical(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def env(args):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", args.package):
        raise SystemExit("请输入一个有效的包名。")
    package = canonical(args.package)
    found = False
    prefixes = list(directories(ENVS).values())
    if package in {"raspa3", "raspalib"}:
        app = Path("/public/software/raspa3")
        if app.is_dir():
            prefixes.extend(p for p in directories(app).values() if (p / "conda-meta").is_dir())
    for prefix in prefixes:
        versions = set()
        for p in (prefix / "conda-meta").glob("*.json"):
            if not canonical(p.name).startswith(package + "-"):
                continue
            meta = json.loads(p.read_text(encoding="utf-8"))
            if canonical(meta.get("name", "")) == package:
                versions.add(str(meta["version"]))
        for p in prefix.glob("lib/python*/site-packages/*.dist-info"):
            if not canonical(p.name).startswith(package + "-"):
                continue
            metadata = p / "METADATA"
            if metadata.is_file():
                with metadata.open("rb") as handle:
                    header = BytesHeaderParser().parsebytes(b"".join(iter_header(handle)))
                if canonical(header.get("Name", "")) == package:
                    versions.add(header.get("Version", "?"))
        if versions:
            print(prefix, ", ".join(sorted(versions)))
            found = True
    if not found:
        print("在公共 Miniconda 环境的安装元数据中未查到。其他专用前缀可按模块或实际模板查询。")


def iter_header(handle):
    for line in handle:
        if line in (b"\n", b"\r\n"):
            break
        yield line


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    version = json.loads((SITE / "manifest.json").read_text(encoding="utf-8"))["version"]
    parser.add_argument("--version", action="version", version="yskill " + version)
    sub = parser.add_subparsers(required=True)
    p = sub.add_parser("software")
    p.add_argument("family", nargs="?")
    p.add_argument("--user-type", choices=("hs", "tc"))
    p.add_argument("--match", default="")
    p.add_argument("--limit", type=count, default=12)
    p.set_defaults(run=software)
    p = sub.add_parser("docs")
    p.add_argument("terms", nargs="+")
    p.add_argument("--limit", type=count, default=8)
    p.set_defaults(run=docs)
    p = sub.add_parser("env")
    p.add_argument("package")
    p.set_defaults(run=env)
    args = parser.parse_args()
    try:
        args.run(args)
    except (OSError, ImportError) as error:
        raise SystemExit(f"无法读取公共软件目录，请在集群 login01 核对共享挂载。{error}") from error


if __name__ == "__main__":
    main()
