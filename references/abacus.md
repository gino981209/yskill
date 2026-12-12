# ABACUS 的基组、求解器与 CPU/GPU 选择

## 选稳定版还是 Beta15

未指定版本时，已有项目沿用原版本，新项目优先选 3.10.1 LTS。`module load abacus` 默认加载 3.10.1 的 8173M CPU 版。要试新版，明确选择 `3.11.0-beta15`。GPU 作业选对应的 GPU 模板，单独申请 GPU 不会切换 ABACUS 构建。

| 资源 | Beta15 模块 | 核时用户分区 | 套餐用户分区 |
|---|---|---|---|
| 8173M | `abacus/3.11.0-beta15-8173m` | `cpu-8173m` | `cpu-8173m`，扣核时 |
| P100 16 GB | `abacus/3.11.0-beta15-p100` | `gpu-8p100-hs` | `gpu-8p100-tc` |
| V100 | `abacus/3.11.0-beta15-v100` | `gpu-8v100-16g-hs` | `gpu-8v100-32g-tc` |

套餐 GPU 须有对应分区的有效套餐。三种核时模板均已实投。套餐模板已核对复制、分区和资源行，V100 实算用 16 GB 卡，32 GB 卡尚未实测。

## 在 login01 准备和提交 Beta15

以核时用户、单张 V100 16 GB 的平面波自洽计算为例。在算例目录运行 `yskit`，选择「第一性原理计算 → ABACUS → 3.11.0-beta15 → 复制 Slurm 脚本 → 核时用户 → v100」，再选对应脚本。按实际文件名执行。

```bash
cat sub_abacus_3.11.0-beta15_v100-16g.sh
cat STRU
cat KPT
cat INPUT
vim INPUT
```

脚本中 `--partition` 选分区，`--gres=gpu:v100-16g:1` 申请一张卡，`--ntasks=1`、`--cpus-per-task=2` 对应 1 个 MPI 进程和 2 个线程。脚本会加载表中模块。确认 STRU 中的赝势和轨道文件名能在 INPUT 指定的 `pseudo_dir`、`orbital_dir` 找到，移除指向旧机器的失效绝对路径。

按现有计算方法修改 INPUT 中的对应行，不重复添加关键字。PW 算例可用 `basis_type pw`、`device gpu`、`ks_solver cg`。LCAO 算例保留 `basis_type lcao` 和数值轨道，单卡用 `device gpu`、`ks_solver cusolver`，CPU 用 `device cpu`、`ks_solver genelpa`。GPU 版的 LCAO HSE 已跑通，cuSOLVER 负责对角化，精确交换 EXX 仍在 CPU 执行，不要设置 `device_exx gpu`。小体系先核对能带数，只有 5 条能带的 Si₂ HSE 算例将 CPU 脚本改为 `#SBATCH --ntasks=4` 后通过。

```bash
sbatch sub_abacus_3.11.0-beta15_v100-16g.sh
squeue -u "$USER"
```

例如返回作业号 12345，结束后用 `less 12345.out` 看版本、设备和 `FINISH Time`。设备名可能在 `RUNNING WITH DEVICE` 的下一行，检查是否显示所申请的 Tesla 型号与数量。用 `less OUT.ABACUS/running_scf.log` 找最后一步的 `#SCF IS CONVERGED#` 和 `!FINAL_ETOT_IS`。自定义了 suffix 就换成对应的输出目录。结构优化还要看 `running_relax.log` 的离子步收敛信息。

## 在相同计算方法下比较布局

在独立副本准备 INPUT、STRU、KPT、实际赝势，LCAO 还需数值轨道。分别固定 basis_type、ks_solver、k 网格、初始电荷和精度。8173M 用公共 oneAPI/Intel MPI/MKL 构建，从 28 MPI × 2 线程起，与 56×1 对照。单 P100/V100 用公共 GCC/CUDA 构建，从 1×2 起。如扩到 2/4 卡，核对实际程序对该基组、求解器和卡数的支持及每卡映射。

Beta15 在 8173M、P100、V100 16 GB 各做了 7 组与 3.10.1 的同输入对照，覆盖 PW 单 k 点、多 k 点、默认求解器、LCAO PBE、LCAO HSE、短结构优化及单精度 PW。P100 和 V100 还各测了单节点双卡 PW，共 23 组。双卡例用 2×2×2 k 网格，将脚本的 GPU 数和 `--ntasks` 都改为 2，保留每进程 2 线程，在 INPUT 中设 `kpar 2`。仅在 k 点适合分组时试用，跨节点、四卡和多卡 LCAO 需另测。比较版本性能时显式固定求解器，默认求解器另作一组。以下旧版计时不能用作 Beta15 加速比。

## 读取实测结果

读 `OUT.*/running_scf.log` 的迭代数、最终能量和时间表。下表是本站 ABACUS 3.10.1 的 Si216、Γ 点样例，每个配置测一次，从 MPI 启动计至程序退出。同一行内比较 CPU 与 GPU。

| 基组与求解器 | 8173M 单节点 56 核 | 单张 V100 16 GB |
|---|---:|---:|
| PW / CG | 7446 秒 | 981 秒 |
| LCAO / ELPA | 74 秒 | 184 秒 |

PW 在这个例子里用单卡较快，LCAO 用 CPU 较快。Si216 的 PW 换成 2×2×2 网格后，实测单 V100 16 GB 显存不足。回答用户前应先确认基组、求解器、k 网格和卡的显存。[ABACUS 编译器、六种规模与多卡实测](https://yuansuan.top/docs/abacus-compiler-performance/)
