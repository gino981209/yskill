# Quantum ESPRESSO（QE）的进程、线程和 k 点池

## 8173M 上的 QE 7.6

先运行 `python3 "$Y/scripts/lookup.py" software qe --match 7.6 --cpu-layout` 查看当前模板。Y 指向 yskill 目录。用 `yskit` → 第一性原理计算 → Quantum ESPRESSO → 7.6 → 复制 Slurm 脚本 → 对应用户类型 → 8173m。核时和套餐用户使用相同的 CPU 布局，均按整节点每小时 56 核时扣费。

- **pw.x** 从 56 个 MPI 进程 × 每进程 1 线程开始。小体系尤其是单 Γ 点可先试 28×2。较大体系可加测 48×1，无需屏蔽物理核心。旧脚本不会自动更新。
- **ph.x、neb.x** 保留 28×2。分别对比 PHONON 或 NEB 的 WALL、启动开销与总作业时间。声子先用匹配布局准备 SCF，核对 prefix、outdir 和频率。NEB 要看路径收敛和势垒，达到 nstep_path 上限时即使有 JOB DONE 也不能当作收敛。
- 单 V100 的 7.6 旧实测起点是 1×2。以 GPU 专用脚本为准，不套用 CPU 参数。

运行 `cat sub_qe_7.6_8173m_pw.sh` 查看全文。用 `vim sub_qe_7.6_8173m_pw.sh` 按 i 修改，Esc 后输入 `:wq` 并回车保存退出。示例为默认布局，测试 28×2 时两行一起改。

```bash
#SBATCH --ntasks=56
#SBATCH --cpus-per-task=1
```

保留 `export OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK}"` 及 mpirun 的进程变量。按实际文件改 `INPUT_FILE="pw.in"`。用户授权后再用 `sbatch sub_qe_7.6_8173m_pw.sh` 提交，检查作业号对应的 .out 文件。

## 比较布局与排查慢作业

1. 先对照版本、赝势校验值、能带、截断、占据、k 网格、初始结构、对角化方法和收敛阈值。按同样的初始条件准备独立目录与 outdir，不能共享运行中的临时文件。查看输出的 Number of MPI processes 和 Threads/MPI process。分配 56 核不等于全程用满 56 核。
2. 优先同节点、交换顺序各试两次。relax 对齐相同轮数，比较电子迭代数及每次耗时。短测只报速度，不能把 electron_maxstep 截断当作已收敛。完整 SCF 同时核对 convergence has been achieved、JOB DONE、最终能量和受力。分开记录 PWSCF WALL、含 MPI 启动的墙时和 Slurm Elapsed。
3. 单独测试 k 点设置。若原输入是 `K_POINTS automatic` 加 `1 1 1 0 0 0`，且方法支持，可把两行合为一行 `K_POINTS gamma`，不保留数字行。核对输出 gamma-point specific algorithms are used，再对照能量和受力。不要用于非共线、偏移或多 k 点计算。单 Γ 点只用 1 池。多 k 点可在 pw.x 后、-in 前加 `-nk 2`，要求足够的 k 点及 MPI 进程数可被池数整除。
4. [官网 QE 使用技巧](https://yuansuan.top/docs/compute-bench-qe/)中的公开实测为 QE 7.6、25 Ry、完整自洽、含启动开销。Si216 单 Γ 点 28×2、48×1、56×1 分别为 24.46、18.00、19.27 秒。Si64 单 Γ 点以 28×2 更快，换 3×3×3 网格后 56×1 更快。不能承诺某一布局普遍最优。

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
