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

## AbacusCopilot 0.1.38.4 使用指南

在 login01 进入单独的计算目录。准备好 POSCAR 或 CIF，先备份已有的 INPUT、STRU、KPT，生成操作可能覆盖同名文件。

    module load abacuscopilot
    abacuscopilot

简写为 abacp。用 abacp --list-tasks 查看任务，9902 查看个人配置，9901 调整配置。首次读取配置时在 ~/.abacuscopilot/config.yaml 保存个人设置。加载模块本身不会改写 .bashrc 或激活其他 Python 环境。

### 选择 SG15 或 APNS v1

AbacusCopilot 0.1.38.4 默认使用 SG15。要用 APNS，在 login01 的新算例目录加载 `abacuscopilot`，运行 `abacp`，进入任务 `101`。完成基组等选择后，在选库处选 `2`（APNS v1）。使用 LCAO 时再选 `1`（efficiency）。选择会保存到个人配置，后续直接调用任务也会沿用。用 `abacp -task 9902` 核对路径。切回默认库时重新进入选库步骤选 `1`（SG15）。

APNS 含 70 种元素的赝势，其中 69 种有配套轨道。U 只有赝势，需要用平面波或另备匹配轨道。Cs 的 efficiency 默认选 10 au。当前没有 precision 系列。已核对选库与输入生成，实际计算需验证截断能、基组和收敛性。换库后检查 STRU 引用的实际文件，避免沿用旧目录的同名数据。

### 以 POSCAR 为例

    abacp -task 202
    abacp -task 101 --basis lcao --solver genelpa
    abacp -task 301
    cat STRU INPUT KPT
    abacp -task 603

202 生成 STRU，使用 CIF 时改用 abacp -task 201 Si.cif。101 准备自洽输入。301 生成 KPT。确认当前路径存在 STRU 引用的赝势和轨道，缺文件时先补齐。603 只做基础检查。用 vim INPUT 确认计算参数，手写 KPT 时删除 INPUT 中的 kspacing。用 Gamma 单点时同时核对 gamma_only 和 KPT。

### 提交计算

执行 yskit → 第一性原理计算 → ABACUS → 选择版本 → 复制 Slurm 脚本。按用户类型选择 CPU 或 GPU。核时用户 GPU 选 hs，套餐用户 GPU 选有效套餐的 tc。不要直接提交上游 602 通用脚本，604 会实际批量提交。登录节点只做轻量前后处理。

LCAO 示例中 CPU 使用 device cpu 和 ks_solver genelpa，单卡 GPU 使用 device gpu 和 ks_solver cusolver。平面波可用 abacp -task 101 --basis pw，再核对 device 和 ks_solver，单卡示例使用 cg。CPU 稳定版示例为

    cat sub_abacus_3.10.1_8173m.sh
    sbatch sub_abacus_3.10.1_8173m.sh

### 读取结果

到各自的作业目录执行 abacp -task 701 查看自洽结果。按需要准备能带路径或态密度计算，得到相应数据后用 801 和 901 绘图。无桌面时直接输出 PNG。107 和 108 分别准备截断能、K 点测试，建议分两个目录操作，核对每个子目录的 INPUT 和 KPT 后逐个提交，结束后回各自父目录用 109 分析。测试网格上的能量不能替代正式能带路径。

### 版本与数据

本集群对 701、801、901 的日志及文件读取做了兼容修正。安装目录下的 source/LICENSE、source/PP-Orb/README.md 及各库说明保留原始版权与引用信息。SG15 赝势版权归加州大学董事会所有，按 CC BY-SA 4.0 使用。镧系 f-core 补充库面向三价金属，单质体系尤其需要核实适用性。SG15 和 APNS 之外的系列请核对并自行配置，引用及再分发请遵循各数据源说明。

在 yskit 中选其他工具 → AbacusCopilot → 0.1.38.4 也能直接启动。普通硅算例在 ABACUS 3.10.1 与 3.11.0-beta15 的 CPU 和 V100 上验证过 PW、LCAO。不要将其推广为所有材料、所有求解器的验证。

任务 3303 用一份 path_*frames.traj 或 00、01、02 等编号目录下的 STRU 或 POSCAR 生成 neb.yaml。检查实际参数与文件路径，运行 module load atst-tools 和 atst config validate neb.yaml，再从 yskit → 第一性原理计算 → ATST-Tools → 2.3.3 复制对应单节点脚本。已有 neb.yaml 会保留，任务不会改写个人提交脚本。详见 [ATST-Tools](atst-tools.md)。

## 按方法选脚本

在输入目录运行 `yskit`，选择「第一性原理计算 → ABACUS → 按计算方法和硬件选脚本」。选计算方法、用户类型、硬件和版本，核对模块、分区、卡数与 MPI × 线程。选「复制到当前目录」，再用 cat 阅读、vim 修改。此入口仅复制脚本，不会更改输入参数或提交作业。

AI 助手在技能目录可离线查模板清单。例如：

```bash
python3 scripts/dft_select.py abacus pw hs cpu
python3 scripts/dft_select.py abacus pw tc v100
```

pw 对应平面波，lcao 对应局域轨道，hse 为 LCAO 杂化泛函试用入口，仅列 3.11.0-beta15。普通项目先选 3.10.1。 hs 和 tc 分别对应核时与套餐，硬件可选 cpu、p100、v100。可加 `--version` 选择清单内的版本。脚本来自发布时的快照，提交前核对 login01 当前模板。
