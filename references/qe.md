# Quantum ESPRESSO（QE）的 MPI、线程与 k 点池

准备 pw.in 与匹配 UPF，各试算单独设 outdir，保持 ecutwfc/ecutrho、占据、k 网格和 conv_thr 不变。CPU 28×2 和单 V100 1×2 是已测起点。CPU 再试 56×1、14×4。多 k 点可在模板的 pw.x 后、-in 前加 -nk 2（等价 -npool 2），MPI 进程总数应能被池数整除且有足够 k 点。Γ 单点用 1 池。ph.x、neb.x 的 image/pool 分配和输入独立核对。

核对输出中的实际 pools 与迭代数。正常结束看 JOB DONE.、PWSCF 的 WALL 时间和最终能量，同时记录 Slurm 墙时。[QE 实测](https://yuansuan.top/docs/compute-bench-qe/)

## 8.0dev-dmqe GPU 优化分支

本集群的 `8.0dev-dmqe` 是 Discovered Materials 的 QE 开发分支，构建固定在提交 `459623780e8c938720d58040ec170eb3261c8c09`。提供 `pw.x` 和 `ph.x`，分别用于 HSE/PBE0 杂化泛函与 DFPT 声子。需要 NEB 等其他组件时选具备该组件的 QE 7.6 模块，默认模块为 `qe/7.6-8173m`。

| GPU | module | 核时分区 | 套餐分区 |
|---|---|---|---|
| P100 | `qe/8.0dev-dmqe-p100` | `gpu-8p100-hs` | `gpu-8p100-tc` |
| V100 | `qe/8.0dev-dmqe-v100` | `gpu-8v100-16g-hs` | `gpu-8v100-32g-tc` |

在算例目录执行 yskit，选择「第一性原理计算 → Quantum ESPRESSO → 8.0dev-dmqe → 复制 Slurm 脚本」，按账号类型、GPU 和 PW/PH 选模板。默认单卡、单 MPI 进程、4 个 OpenMP 线程。此前普通版的线程或多卡参数需要按各版本单独检查。

- **杂化泛函**用 PW 模板。在 `&SYSTEM` 设置 `input_dft='hse'` 或 `input_dft='pbe0'`。提交时可传入输入文件名，如 `sbatch sub_qe_8.0dev-dmqe_v100_pw.sh pw.in`。输出出现 `EXX-GPU: vexx takes the batched fast path` 表示走了批量精确交换路径。
- **DFPT 声子**先用同版本 PW 模板完成 SCF，再以 PH 模板提交，例如 `sbatch sub_qe_8.0dev-dmqe_p100_ph.sh ph.in`。`ph.in` 的 `prefix`、`outdir` 要和 SCF 一致，`outdir` 要能从两个作业的节点访问。输出出现 `DFPT device engine:` 表示走了设备端求解器。
- 对比优化路径时固定输入、赝势和精度，每套分别建输出目录。可用 `QE_PH_DEV=0` 或 `QE_EXX_FAST=0` 关闭相应快路径。记录输出是否实际进入快路径，再比较 WALL 时间、能量与声子频率。实际适用性取决于体系和输入。
- 公共脚本的求解验证覆盖 P100 单卡 DFPT 和 V100 16 GB 单卡 HSE。V100 32 GB 套餐脚本使用同一 sm_70 构建。

查询版本可执行 `python3 "$Y/scripts/lookup.py" software qe --match 8.0dev-dmqe`。Y 指向技能目录。
