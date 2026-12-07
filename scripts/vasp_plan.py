#!/usr/bin/env python3
"""为普通单体系 VASP 计算列出第一轮候选，不改输入，不提交作业。"""
import argparse
import re
from pathlib import Path


def positive(text):
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("请输入正整数")
    return value


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--backend", choices=("cpu", "gpu"), required=True)
    p.add_argument("--ranks", type=positive, required=True, help="CPU 纯 MPI 总进程数，或 GPU 一卡一进程的卡数")
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--nkpts", type=positive)
    src.add_argument("--outcar", type=Path)
    p.add_argument("--kpar", type=positive, help="第二轮固定已选 KPAR")
    args = p.parse_args()
    nkpts = args.nkpts
    if args.outcar:
        try:
            with args.outcar.open(errors="replace") as src:
                for line in src:
                    match = re.search(r"\bNKPTS\s*=\s*([1-9][0-9]*)\b", line)
                    if match:
                        nkpts = int(match[1])
                        break
        except OSError as err:
            p.error(str(err))
        if nkpts is None:
            p.error("OUTCAR 未找到实际 NKPTS，请核对后指定 --nkpts")
    ranks = args.ranks
    kpars = ([args.kpar] if args.kpar else
             [k for k in (1, 2, 4, 7, 8) if k <= nkpts and ranks % k == 0])
    print(f"当前普通单体系：{ranks} MPI ranks，实际 NKPTS={nkpts}。下列均为候选。")
    for kpar in kpars:
        if kpar > nkpts or ranks % kpar:
            p.error("KPAR 应整除 MPI ranks 且不超过实际 NKPTS")
        group = ranks // kpar
        common = f"KPAR={kpar:<2}  每组 {group} ranks  " + ("k 点均分" if nkpts % kpar == 0 else "k 点略不均分")
        if args.backend == "cpu":
            cores = [n for n in (1, 2, 4, 7, 8, 14, 28) if group % n == 0]
            print(common + "  可选 NCORE=" + ",".join(map(str, cores)))
        else:
            print(common + ("  NSIM=8,16,32,64（逐项测试）" if args.kpar else "  固定 NSIM=32") + "  NCORE=1")
    if args.backend == "cpu":
        print("使用纯 MPI，OMP_NUM_THREADS=1，删除旧 NPAR。")
        if len(kpars) == 1:
            print("固定上列 KPAR，在组内挑 2–3 个合法 NCORE 试算。")
        else:
            print("先固定共同合法的 NCORE 比 KPAR，再选少量合法组合交叉复测。")
    else:
        if args.kpar:
            print("每卡一 MPI rank，各 NSIM 使用同一分配和输入。")
        elif len(kpars) == 1:
            print(f"只需测试 KPAR={kpars[0]}，用 --kpar {kpars[0]} 列出 NSIM 候选。")
        else:
            print("每卡一 MPI rank。第一轮选出较快的 1–2 个 KPAR，再用 --kpar 分别生成 NSIM 候选。")


if __name__ == "__main__":
    main()
