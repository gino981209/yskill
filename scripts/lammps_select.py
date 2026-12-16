"""Look up maintained LAMMPS builds. Also shipped with yskill for offline queries."""
import argparse
import json
import re
import shlex
from pathlib import Path

ROOT = Path("/public/slurm_scripts")
TIERS = {"hs": "核时用户", "tc": "套餐用户"}
HARDWARE = {"cpu": "8173M CPU", "p100": "P100", "v100": "V100"}
BACKENDS = {"mpi": "CPU MPI", "gpu": "传统 GPU 包", "kokkos": "KOKKOS"}
ALL = "all"


def load_catalog():
    here = Path(__file__).resolve().parent
    path = (here.parent / "references" if here.name == "scripts" else here / "data") / "lammps-builds.json"
    return json.loads(path.read_text(encoding="utf-8"))


def script_facts(path):
    body = path.read_text(encoding="utf-8")
    result = {}
    patterns = {
        "module": r"^\s*module\s+load\s+(lammps/[\w.-]+)(?:\s|$)",
        "partition": r"^\s*#SBATCH\s+--partition=(\S+)",
        "gres": r"^\s*#SBATCH\s+--gres=(\S+)",
    }
    for key, pattern in patterns.items():
        values = re.findall(pattern, body, flags=re.MULTILINE)
        if len(values) != 1 and not (key == "gres" and not values):
            raise ValueError(f"{path.name} 中的 {key} 需要重新核对")
        result[key] = values[0] if values else None
    return result


def matches(catalog, case, hardware, account):
    allowed = None if case == ALL else catalog["cases"][case]["modules"]
    return [build for build in catalog["builds"]
            if build["hardware"] == hardware and account in build["templates"]
            and (allowed is None or build["module"] in allowed)]


def describe(catalog, build, case, account):
    script = build["templates"][account][0]
    lines = [f"module load {build['module']}", f"构建  {BACKENDS[build['backend']]}",
             f"分区  {script['partition']}"]
    if script["gres"]:
        lines.append(f"模板申请  {script['gres']}")
    lines.append(f"公共脚本  {ROOT / script['path']}")
    if case != ALL:
        info = catalog["cases"][case]
        lines.extend([info["scope"], *info["references"]])
        if info.get("arguments"):
            lines.append(f"提交示例  sbatch {shlex.quote(Path(script['path']).name)} {info['arguments']}")
    else:
        if build["default"]:
            lines.append("当前 Lmod 默认构建")
        if build["dependencies"]:
            lines.append("模块声明的依赖  " + "、".join(build["dependencies"]))
        cases = [item["label"] for item in catalog["cases"].values() if build["module"] in item["modules"]]
        lines.append("选型表已登记的场景  " + ("、".join(cases) if cases else "仅收录模块和模板"))
    if build.get("note"):
        lines.append(build["note"])
    return "\n".join(lines)


def checked_template(root, build, account):
    script = build["templates"][account][0]
    path = (root / script["path"]).resolve()
    if not path.is_relative_to((root / (account + "_user") / "lammps").resolve()):
        raise ValueError("模板路径与用户类型不一致")
    expected = {"module": build["module"], "partition": script["partition"], "gres": script["gres"]}
    if script_facts(path) != expected:
        raise ValueError("公共脚本的模块或资源已经变更，请从版本菜单核对当前模板")
    return path


def wizard(root, choose, back, copy_script):
    catalog = load_catalog()
    cases = [(key, val["label"]) for key, val in catalog["cases"].items()]
    steps = [("选择势函数或功能", cases + [(ALL, "按硬件查看全部构建")]),
             ("选择硬件", list(HARDWARE.items())), ("选择用户类型", list(TIERS.items()))]
    picks = []
    notice = ""
    while True:
        try:
            context = [dict(options)[key] for (_, options), key in zip(steps, picks)]
            if len(picks) < len(steps):
                title, options = steps[len(picks)]
                if len(picks) == 1 and picks[0] != ALL:
                    allowed = set(catalog["cases"][picks[0]]["modules"])
                    hardware = {b["hardware"] for b in catalog["builds"] if b["module"] in allowed}
                    options = [(key, label) for key, label in options if key in hardware]
                picks.append(choose(title, options, context=context, notice=notice, columns=1))
            else:
                case, hardware, account = picks
                builds = matches(catalog, case, hardware, account)
                if not builds:
                    notice = catalog["cases"].get(case, {}).get("unavailable", "此组合没有对应模板。")
                    picks.pop()
                    continue
                selected = choose("选择构建", [(b, b["module"].removeprefix("lammps/")) for b in builds],
                                  context=context, notice=notice, columns=1)
                try:
                    choose("提交脚本", [(True, "复制到当前目录")],
                           context=describe(catalog, selected, case, account).splitlines(), columns=1)
                    dest = copy_script(checked_template(root, selected, account), Path.cwd())
                    notice = f"脚本已复制\n文件    {dest}\n用 cat 查看脚本，用 vim 修改后再提交。"
                except back:
                    notice = ""
                except (ValueError, OSError) as error:
                    notice = f"未复制：{error}"
                continue
            notice = ""
        except back:
            if not picks:
                return
            picks.pop()
            notice = ""


def arguments(parser):
    parser.add_argument("--case", dest="case", metavar="场景", help="场景代号，all 表示全部构建")
    parser.add_argument("--hardware", choices=HARDWARE)
    parser.add_argument("--account", choices=TIERS)


def query(args):
    catalog = load_catalog()
    if not any((args.case, args.hardware, args.account)):
        print("可选场景")
        for key, val in catalog["cases"].items():
            print(f"  {key:<12} {val['label']}")
        print("  all          按硬件查看全部构建\n示例  --case eam --hardware p100 --account hs")
        return
    if args.case not in (*catalog["cases"], ALL) or not (args.hardware and args.account):
        raise ValueError("请同时指定有效的 --case、--hardware 和 --account。无参数可列出场景。")
    builds = matches(catalog, args.case, args.hardware, args.account)
    if not builds:
        print(catalog["cases"].get(args.case, {}).get("unavailable", "此组合没有对应模板。"))
    for build in builds:
        print(describe(catalog, build, args.case, args.account), end="\n\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    arguments(parser)
    try:
        query(parser.parse_args())
    except (OSError, ValueError) as error:
        parser.exit(2, f"{error}\n")
