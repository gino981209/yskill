#!/usr/bin/env python3
"""只读查询本集群公开的模块、分区并发和作业内存、yskit 模板、Python 环境和官网指南。"""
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
ALIASES = {"atst": "atst-tools", "atst_tools": "atst-tools", "abacp": "abacuscopilot", "acuscopilot": "abacuscopilot", "dp-gen2": "dpgen2", "dp-gen": "dpgen", "quantum espresso": "qe", "quantum-espresso": "qe", "ms": "materials-studio",
           "materials studio": "materials-studio", "deepmd": "deepmd-kit", "multiwfn": "multiwfn_nogui",
           "gmx": "gromacs", "g16": "gaussian", "vtst": "vtstscripts", "raspalib": "raspa3"}
MS_ENGINES = {key: key for key in ("amorphouscell", "cantera", "castep", "dftb", "dftbpara",
                                  "dmol3", "forcite", "gulp", "kinetix", "materialsscript",
                                  "mesodyn", "onetep", "qmera", "vamp")}
MS_ENGINES.update({"dmol³": "dmol3", "dftb+": "dftb", "materials script": "materialsscript"})
ANSYS_PRODUCTS = {
    "fluent": "fluent", "mechanical apdl": "mapdl", "mapdl": "mapdl",
    "cfx": "cfx", "cfx-pre": "pre", "cfd-post": "post", "workbench": "wb",
    "rocky": "rocky", "ls-dyna": "lsdyna", "lsdyna": "lsdyna", "fdtd": "fdtd",
    "aedt": "aedt", "polyflow": "polyflow", "icem": "icem", "aqwa": "aqwa",
    "system coupling": "sysc", "turbogrid": "tg",
}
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


def cpu_layout(body):
    """Read the single-node request, without executing any user or template code."""
    def option(name):
        match = re.search(r"^\s*#SBATCH\s+--" + name + r"(?:=|\s+)(\d+)(?=\s|$)", body, re.M)
        return match[1] if match else None
    per_node = option("ntasks-per-node")
    tasks = option("ntasks") or per_node or "?"
    threads = option("cpus-per-task") or "?"
    info = f"{'每节点' if per_node else '申请'} {tasks} × {threads}"
    if "串行入口" in body:
        info += "，脚本标注串行入口"
    if "export MS_DFTB_AUTO=1" in body:
        info += "，DFTB+ 按输入自动选择进程数"
    return info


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
    engine = MS_ENGINES.get(raw) if raw not in families else None
    family = "vasp" if cp_vasp else ALIASES.get(raw, raw)
    if engine:
        family = "materials-studio"
    product = ANSYS_PRODUCTS.get(raw) if raw not in families else None
    if product:
        family = "ansys"
    if family not in families:
        raise SystemExit("未找到该公共软件入口。Python 库可用 env 包名查询，功能可用 docs 关键词查询。")
    terms = (args.match.casefold(), "cpvasp") if cp_vasp else (args.match.casefold(),)
    if family == "materials-studio" and args.match.casefold() in MS_ENGINES:
        selected = MS_ENGINES[args.match.casefold()]
        if engine and selected != engine:
            raise SystemExit("MS 模块名与 --match 指定的模块不一致。")
        engine, terms = selected, ()
    if family == "ansys" and not product and args.match.casefold() in ANSYS_PRODUCTS:
        product = ANSYS_PRODUCTS[args.match.casefold()]
        terms = ()
    # A solver or device selector filters templates, not the shared CAE module.
    module_terms = () if family in ("ansys", "comsol") else terms
    modnames = [name for group in groups.values() if family in group
                for name in modules(group[family]) if all(term in name.casefold() for term in module_terms)]
    def legacy_deepmd(name):
        return "3.2.0-offline" in name or "deepmd-3.2.0-plumed-2.9.4" in name

    modnames.sort(key=legacy_deepmd)
    print(f"{family} 的匹配模块（{len(modnames)}）")
    show_limited(modnames, args.limit)
    if family in {"abacus","cp2k"}:
        print("  运行 yskit，选择软件 → 按计算方法和硬件选脚本。")
    if family in {"gaussian","materials-studio"}:
        print("  默认本地临时盘。Gaussian、CASTEP、DMol³、ONETEP、QMERA 可选共享脚本，全群共一个名额。")
    if family == "qe" and "qe/7.6-8173m" in modnames:
        print("  QE 7.6 8173M 的 pw.x 默认 56×1，小体系可试 28×2。ph.x、neb.x 默认 28×2。")
        print("  用 cat 核对个人脚本。仅无偏移的单 Γ 点且方法支持时测试 K_POINTS gamma。详见 references/qe.md。")
    if family == "uspex" and "uspex/26.5" in modnames:
        print("  26.5 请显式加载 module load uspex/26.5，登录节点仅查看 uspex --help 或准备文件。")
        print("  通过 yskit 提交：ase 为内置 MatterSim / DPA4（CPU），vasp 支持 8173m、P100、V100。")
        print("  新旧版本的启动和续算参数不同，详见 references/uspex.md。")
    if family in {"deepmd-kit", "lammps"} and any("3.2.0" in name for name in modnames):
        print("  DeePMD 3.2.0 离线版已撤下公共入口。新作业用 deepmd-kit/3.2.0 或名称含 deepmd-3.2.0-source 的 LAMMPS。")
    if family == "abacus" and any(name.startswith("abacus/3.11.0-beta15-") for name in modnames):
        rule = MODULES / "apps/abacus/.modulerc.lua"
        if rule.is_file() and 'module_version("abacus/3.10.1-8173m", "default")' in rule.read_text().splitlines():
            print("  默认模块为 abacus/3.10.1-8173m。试用 Beta15 请在 yskit 中选择 3.11.0-beta15。")
        print("  Beta15 单卡 LCAO 用 device gpu 和 ks_solver cusolver。HSE 的 EXX 在 CPU 执行。详见 references/abacus.md。")
    if args.cpu_layout:
        print("  CPU 模板按任务数 × 每任务 CPU 核数显示，实际并行度请查程序输出。")
    if family == "materials-studio":
        print("  MS 单节点 CPU 作业。小体系的实际进程数可能较少，详见 references/materials-studio.md。")
    if family in {"apptainer", "singularity"}:
        print("  运行时装在节点本地。容器启动失败时请在作业中核对 apptainer --version，详见 references/software.md。")
    if family == "gaussian":
        print("  Gaussian 通过 yskit → Gaussian → 安装到个人目录，然后使用个人 CPU 提交脚本。")
    if family == "atst-tools" and modnames:
        print("  yskit → 第一性原理计算 → ATST-Tools，选择 2.3.3（ABACUS）或 2.3.3-deepmd。")
        print("  登录节点仅准备输入和分析，计算使用 Slurm。详见 references/atst-tools.md。")
    if family == "abacuscopilot" and modnames:
        print("  登录节点运行 module load abacuscopilot 后执行 abacp，也可从 yskit 的其他工具启动。")
        print("  可用 abacp 的 101 选择 APNS v1 赝势和 efficiency 轨道，默认库为 SG15。")
        print("  计算用 yskit → 第一性原理计算 → ABACUS 复制脚本。详见 references/abacus.md。")
        return
    if family == "ansys":
        print("  工程仿真（CAE） → ANSYS → 2025R2。yskit ansys 按求解器和资源选脚本，yskit ansys --results 查实测。详见 references/ansys.md。")
    if family == "comsol":
        print("  工程仿真（CAE） → COMSOL Multiphysics。yskit comsol --guide 查模型要求。GPU 模板需在模型中启用 cuDSS。详见 references/comsol.md。")
    if family == "mace":
        print("  mace/0.3.16 支持 DFT-D3。先检查训练参考是否已含色散修正。详见 references/mace.md。")
    if family == "dpgen2":
        print("  FP 标注可选 VASP 或 DeePMD 教师模型。教师使用 .pth 或 .pb 冻结模型，无需 INCAR 和赝势。")
        print("  运行 yskit，选择机器学习势 → DPGEN2 → 0.1.0 → 生成主动学习工作流。login01 启动主控，计算通过 Slurm，详见 references/dpgen2.md。")
        return
    if family == "yskit":
        print("  登录后运行 yskit，选择查询本人账户状态。")
    sys.dont_write_bytecode = True
    sys.path.insert(0, "/public/toolkit/yskit")
    if family == "dpgen":
        from dpgen_config import installed_catalog
        catalog = installed_catalog()
        print("  运行 yskit，选择机器学习势 → DP-GEN → 版本 → 生成 DP-GEN 配置与运行脚本。")
        for version, module in catalog["deepmd"].items():
            for builds in catalog["lammps"][version].values():
                for hardware in builds.values():
                    for backend in hardware.values():
                        line = f"{module} → {backend}"
                        if args.match.casefold() in line.casefold():
                            print("  "+line)
        return
    from yskit import slurm_scripts
    for tier in ([args.user_type] if args.user_type else ["hs", "tc"]):
        group = templates[tier]
        paths = slurm_scripts(group[family]) if family in group else []
        result = []
        for p in paths:
            if product and p.parent.name.casefold() != product:
                continue
            if engine and p.name.casefold() not in (f"sub_ms2024_{engine}.sh", f"sub_ms2024_{engine}_shared.sh"):
                continue
            if not all(term in str(p.relative_to(TEMPLATES)).casefold() for term in terms):
                continue
            body = p.read_text(encoding="utf-8", errors="replace")
            partition = re.search(r"^\s*#SBATCH\s+(?:--partition[=\s]+|-p\s*)([^\s#]+)", body, re.M)
            line = f"{partition[1] if partition else '见脚本'}  {p}"
            if args.cpu_layout:
                if not partition or partition[1] != "cpu-8173m":
                    continue
                line += "\n    " + cpu_layout(body)
            result.append(line)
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


# Host memory in MiB. V100 32 GB subscriptions retain the partition default.
GPU_MEMORY = {
    "gpu-8p100-hs": (16, 32, 124800),
    "gpu-8p100-tc": (16, 32, 124800),
    "gpu-8v100-16g-hs": (16, 32, 187200),
    "gpu-8v100-32g-tc": (22, None, 187200),
}


def limits(args):
    print("cpu-8173m 和 gpu-8v100-16g-hs 各自最多同时运行 10 个作业。")
    print("按登录用户跨账户统计。数组每个运行元素计 1 个，多节点或多卡作业计 1 个。")
    print("达到并发上限仍可提交，等待原因可见 QOSMaxJobsPerUserLimit。")
    print("用 squeue -r -u \"$USER\" -t RUNNING -p 分区名 核查。套餐另查已购卡数。")
    print("cpu-8173m 每节点主机内存默认及上限 180G。GPU 运行 memory 分区名 每节点卡数 查询。")


def memory(args):
    if args.partition == "cpu-8173m":
        if args.cards is not None:
            raise SystemExit("CPU 分区无需卡数，请使用 memory cpu-8173m")
        print("cpu-8173m 每节点主机内存默认和上限均为 180G，可省略内存选项。")
        return
    if args.cards is None:
        raise SystemExit("GPU 分区请提供每节点卡数，范围为 1 至 8。")
    default_gib, cap_gib, node_mib = GPU_MEMORY[args.partition]
    cards = args.cards
    default = min(node_mib, cards * default_gib * 1024)
    maximum = min(node_mib, cards * cap_gib * 1024) if cap_gib else node_mib

    def unit(mib):
        return f"{mib // 1024}G" if mib % 1024 == 0 else f"{mib}M"

    print(f"{args.partition} 每节点 {cards} 卡，主机内存默认 {unit(default)}，上限 {unit(maximum)}。")
    print(f"使用默认值时省略内存选项。按需指定时每节点最多可写 #SBATCH --mem={unit(maximum)}")
    if cap_gib:
        print("每卡默认 16G，最多 32G，受整机容量限制。请勿写 --mem=0。")
    else:
        print("V100 32 GB 套餐沿用每卡默认 22G，受整机容量限制。")
    print("以上为主机内存。GPU 显存取决于卡型。")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    version = json.loads((SITE / "manifest.json").read_text(encoding="utf-8"))["version"]
    parser.add_argument("--version", action="version", version="yskill " + version)
    sub = parser.add_subparsers(required=True)
    p = sub.add_parser("limits", help="查询并发限制和计数方式")
    p.set_defaults(run=limits)
    p = sub.add_parser("memory", help="查询主机内存，GPU 分区需提供每节点卡数")
    p.add_argument("partition", choices=("cpu-8173m", *GPU_MEMORY))
    p.add_argument("cards", nargs="?", type=int, choices=range(1, 9), help="每节点卡数")
    p.set_defaults(run=memory)
    p = sub.add_parser("software")
    p.add_argument("family", nargs="?")
    p.add_argument("--user-type", choices=("hs", "tc"))
    p.add_argument("--match", default="")
    p.add_argument("--cpu-layout", action="store_true",
                   help="只列 cpu-8173m 提交模板，显示申请的任务数 × 每任务 CPU 核数")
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
