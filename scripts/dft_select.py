"""One reviewed CP2K/ABACUS template catalogue, shared with the offline skill."""
import argparse
import hashlib
import json
import re
from pathlib import Path

VERSIONS = {"cp2k": ["2026.2", "2025.2"], "abacus": ["3.10.1", "3.11.0-beta15"]}
ACCOUNTS = {"hs": "核时用户", "tc": "套餐用户"}
DEVICES = {"cpu": "8173M CPU", "p100": "P100 16 GB", "v100": "V100"}
CASES = {
    "cp2k": {
        "pbe": ("Quickstep · 常规 DFT / PBE", "cpu", "同一 water64 示例，8173M 84.755 秒，单 V100 16 GB 211.28 秒。先试 CPU。"),
        "hfx": ("杂化泛函 · HFX", "cpu", "先建立 CPU 基线。hfx3 在单 V100 16 GB 上 Libint 7.335 秒、LibGint 24.02 秒。只比较了积分库。"),
        "ri-hfx": ("杂化泛函 · RI-HFX", "cpu", "先确认辅助基组和内存，固定 RI、截断和精度设置。不能用常规 HFX 的计时推算。"),
    },
    "abacus": {
        "pw": ("平面波 PW · CG", "v100", "3.10.1 Si216 Γ 点 CPU 7446 秒、单 V100 16 GB 981 秒。2×2×2 网格曾超显存。"),
        "lcao": ("局域轨道 LCAO", "cpu", "3.10.1 Si216 Γ 点 ELPA 示例 CPU 74 秒、V100 16 GB 184 秒。切换求解器后需重测。"),
        "hse": ("LCAO · HSE 杂化泛函", "cpu", "本入口使用 Beta15。EXX 在 CPU 上执行，GPU 只辅助对角化。不要设置 device_exx gpu。"),
    },
}
def versions(app, case):
    return ["3.11.0-beta15"] if case == "hse" else VERSIONS[app]

def folder():
    here = Path(__file__).resolve().parent
    return here.parent / "references" if here.name == "scripts" else here / "data"

def generate(root=Path("/public/slurm_scripts")):
    rows = {}
    for app, releases in VERSIONS.items():
        for ver in releases:
            for tier in ACCOUNTS:
                for dev in DEVICES:
                    node = "8173m" if dev == "cpu" else dev
                    card = "p100-16g" if dev == "p100" else ("v100-16g" if tier == "hs" else "v100-32g")
                    model = "p100" if dev == "p100" else card
                    part = "cpu-8173m" if dev == "cpu" else f"gpu-8{model}-{tier}"
                    rel = Path(tier+"_user",app,ver,node)
                    path, = (root/rel).glob("*.sh")
                    code = path.read_text()
                    module = f"{app}/{ver}-{node}"
                    opts = dict(re.findall(r"^#SBATCH --([\w-]+)=(\S+)",code,re.M))
                    gres = None if dev == "cpu" else f"gpu:{card}:1"
                    if (re.findall(r"^module load (\S+)",code,re.M) != [module]
                        or not Path("/public/modulefiles/apps",module+".lua").is_file()
                        or opts.get("partition") != part or opts.get("gres") != gres
                        or (opts["ntasks"],opts["cpus-per-task"]) != (("28","2") if dev=="cpu" else ("1","2"))):
                        raise ValueError(f"请复核公共模板 {path}")
                    rows["/".join((app,ver,tier,dev))] = dict(module=module, partition=part, gres=gres,
                        path=str(rel/path.name), sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                        layout=opts["ntasks"]+"×"+opts["cpus-per-task"])
    return rows

def lookup(app, case, tier, dev, ver=None):
    if case not in CASES[app] or (ver and ver not in versions(app,case)):
        raise ValueError("该方法或版本未列入选型，请从软件版本菜单核对。")
    ver = ver or versions(app,case)[0]
    catalog = json.loads((folder()/"dft-builds.json").read_text())
    item = catalog["/".join([app,ver,tier,dev])]
    cpu = dev == "cpu"
    label, _, evidence = CASES[app][case]
    advice = [label,evidence, f"{item['module']}   {item['partition']}",
              f"MPI × 线程  {item['layout']}    "+("整节点扣核时" if cpu else item["gres"])]
    if app == "cp2k":
        advice += ["核对 input.inp 和基组、势文件。"+("比较 56×1、28×2、14×4。" if cpu else "单卡先试 1×2，留意显存及主机内存。"),
                   "比较 cp2k.out 里的 SCF、ENERGY、TIMING 和结束标志。"]
    else:
        basis = "pw" if case == "pw" else "lcao"
        solver = "cg" if basis == "pw" else ("genelpa" if cpu else "cusolver")
        advice += ["核对 STRU、INPUT、KPT、赝势"+("和轨道文件" if basis=="lcao" else ""),
                   f"INPUT 分行设置 basis_type {basis}，device {'cpu' if cpu else 'gpu'}，ks_solver {solver}。",
                   "核对实际设备、迭代次数和收敛。小体系可减少 MPI 进程。"]
    if not cpu and tier == "tc":
        advice.append("请核对有效套餐。16 GB 卡计时不可套用到 32 GB 卡。")
    advice.append("模板  "+Path(item["path"]).name)
    return item,advice

def checked(root, item):
    path = root/item["path"]
    if not path.resolve().is_relative_to(root.resolve()) or hashlib.sha256(path.read_bytes()).hexdigest()!=item["sha256"]:
        raise ValueError("模板已变化，请回到软件版本菜单核对。")
    return path

def wizard(app, root, choose, back, copy_script):
    picks, notice = [], ""
    while True:
        try:
            steps = [("选择方法",[(k,v[0]) for k,v in CASES[app].items()]),("用户类型",list(ACCOUNTS.items()))]
            if len(picks) >= 2:
                case, tier = picks[:2]
                preferred = CASES[app][case][1]
                devices = dict(DEVICES, v100="V100 32 GB" if tier=="tc" else "V100 16 GB")
                devices[preferred] += " · 可先试"
                steps.append(("选择硬件", list(devices.items())))
                steps.append(("选择版本",[(v,v) for v in versions(app,case)]))
            context = [dict(opts)[v] for (_,opts),v in zip(steps,picks)]
            if len(picks)<4:
                title,opts = steps[len(picks)]
                picks.append(choose(title,opts,context=context,columns=1))
                notice=""
            else:
                item, advice = lookup(app,*picks)
                choose("核对脚本",[(True,"复制到当前目录")],context=advice,notice=notice,columns=1)
                try:
                    dest = copy_script(checked(root,item),Path.cwd())
                    notice = f"脚本已复制到 {dest}\n用 cat 查看、vim 修改，确认后用 sbatch 提交。"
                except (ValueError,OSError) as exc:
                    notice = f"未复制：{exc}"
        except back:
            if not picks:
                return
            picks.pop()
            notice=""

if __name__ == "__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("software",choices=CASES)
    cli.add_argument("method",help="cp2k: pbe/hfx/ri-hfx, abacus: pw/lcao/hse")
    cli.add_argument("account",choices=ACCOUNTS)
    cli.add_argument("hardware",choices=DEVICES)
    cli.add_argument("--version")
    args=cli.parse_args()
    try:
        entry, lines = lookup(args.software,args.method,args.account,args.hardware,args.version)
        print(*lines,entry["path"],sep="\n")
    except ValueError as e:
        cli.error(str(e))
