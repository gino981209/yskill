# yskit使用指南

[官网原文](https://yuansuan.top/docs/yskit-guide/) · [技术支持](index.md#技术支持)

> 以下版本号和菜单为官网演示时的示例。当前技能版本见 `python3 /etc/codex/skills/yskill/scripts/lookup.py --version`，软件与脚本请在 login01 用 `module av` 和 `yskit` 核对。


在登录节点进入自己的算例目录，输入 `yskit`。工具会把脚本复制到当前目录，也会按你的选择生成配置或分析已有输入。先确认当前位置；提交计算时再运行对应的 Slurm 脚本。

[下载与使用 yskill 集群 AI 助手](#yskill)

## 1. 从首页找到功能

```bash
pwd
yskit
```

这是当前首页。输入括号中的数字再按回车进入。`0` 返回上一级，在首页输入 `0` 退出；`q` 可以直接退出。菜单会随公共软件更新，实际操作以屏幕上的软件名和版本为准。

```text
 YSKIT 0.1.0 · 鸢算科技
 ============================================ 账户信息 ============================================
 (1)  查询本人账户状态

 ========================================== 软件与工作流 ==========================================

 AI Agent
 (2)  Codex             (3)  HERDR                   (4)  CC Switch               (5)  Proxy

 第一性原理计算
 (6)  VASP              (7)  Quantum ESPRESSO        (8)  ABACUS                  (9)  CP2K
 (10) GPAW              (11) SIESTA                  (12) Materials Studio

 分子动力学模拟
 (13) LAMMPS            (14) GROMACS                 (15) GPUMD                   (16) RASPA3
 (17) Packmol           (18) Moltemplate

 量子化学计算
 (19) Gaussian          (20) ORCA                    (21) REST                    (22) xTB
 (23) CREST             (24) Molclus

 机器学习势
 (25) DeePMD-kit        (26) DP-GEN                  (27) DPGEN2                  (28) MACE
 (29) MatterSim         (30) PFD-kit                 (31) GPUMDkit                (32) Calorine

 (33) 其他工具

 (0)  退出

请选择：
```

**账户信息**可以单独查询。**软件与工作流**中先选软件，再选版本，最后看这个版本支持的操作。AI Agent 区的 Codex、HERDR、CC Switch 和 Proxy 可查询模块加载命令。“其他工具”打开后才列出 VASPKIT 等工具。选择 LAMMPS 的 DeePMD 构建时，先进入 `lammps-deepmd`，再选具体版本。

## 2. 查询账号、核时余额、GPU 套餐和存储

```bash
yskit
```

在首页「账户信息」下选择「查询本人账户状态」，按回车查看。以下是**演示账号**的完整输出。一个人关联多个计费账户时，按账户查看余额；“默认”标记指出默认账户。套餐用户同一位置还会显示有效 GPU 套餐及到期时间。存储栏单独列出已用、配额和剩余空间。

```text
账号类型：核时用户（demo_hs）

核时余额（每分钟计费）
  demo_hs  1,250.500000 核时（默认）

GPU 套餐
  无有效 GPU 套餐

个人存储
  已用：83.25 GiB
  配额：500.00 GiB  剩余：416.75 GiB
  存储同步：2026-11-30 10:14:45（北京时间）

账户数据更新时间：2026-11-30 10:15:00（北京时间）
```

账户和存储各有更新时间。两类用户的对照示例见[账号类型与计算资源](cluster-usage-guide.md)。

## 3. 复制一个 CPU 脚本并提交

以核时用户运行 CP2K 2026.2 为例。先进入已放好 CP2K 输入文件 `input.inp` 的目录，再运行 `yskit`。下面是一次真实的菜单操作，演示目录统一写成 `~/work/cp2k-demo`。

```text
 YSKIT 0.1.0 · 鸢算科技
 ============================================ 账户信息 ============================================
 (1)  查询本人账户状态

 ========================================== 软件与工作流 ==========================================

 AI Agent
 (2)  Codex             (3)  HERDR                   (4)  CC Switch               (5)  Proxy

 第一性原理计算
 (6)  VASP              (7)  Quantum ESPRESSO        (8)  ABACUS                  (9)  CP2K
 (10) GPAW              (11) SIESTA                  (12) Materials Studio

 分子动力学模拟
 (13) LAMMPS            (14) GROMACS                 (15) GPUMD                   (16) RASPA3
 (17) Packmol           (18) Moltemplate

 量子化学计算
 (19) Gaussian          (20) ORCA                    (21) REST                    (22) xTB
 (23) CREST             (24) Molclus

 机器学习势
 (25) DeePMD-kit        (26) DP-GEN                  (27) DPGEN2                  (28) MACE
 (29) MatterSim         (30) PFD-kit                 (31) GPUMDkit                (32) Calorine

 (33) 其他工具

 (0)  退出

请选择：9
 YSKIT · 鸢算科技


 ============================= CP2K · 选择版本 ==============================
 (1) 2026.2                              (2) 2025.2

 (0) 返回上一级                          (q) 退出 yskit

请选择：1
 YSKIT · 鸢算科技


 ========================== CP2K 2026.2 · 选择操作 ==========================
 (1) 复制 Slurm 脚本                    (2) 查看模块加载命令

 (0) 返回上一级                          (q) 退出 yskit

请选择：1
 YSKIT · 鸢算科技

 CP2K
 2026.2

 ======================== 复制 Slurm 脚本 · 用户类型 ========================
 (1) 核时用户                            (2) 套餐用户

 (0) 返回上一级                          (q) 退出 yskit

请选择：1
 YSKIT · 鸢算科技

 位置：核时用户 > cp2k > 2026.2
 复制到：~/work/cp2k-demo

 =========================== 复制公共 Slurm 脚本 ============================
 (1) 8173m                               (2) p100
 (3) v100

 (0) 返回上一级                          (q) 退出 yskit

请选择：1
 YSKIT · 鸢算科技

 位置：核时用户 > cp2k > 2026.2 > 8173m
 复制到：~/work/cp2k-demo

 =========================== 复制公共 Slurm 脚本 ============================
 (1) sub_cp2k_2026.2_8173m.sh

 (0) 返回上一级                          (q) 退出 yskit

请选择：1
已复制：~/work/cp2k-demo/sub_cp2k_2026.2_8173m.sh
来源：/public/slurm_scripts/hs_user/cp2k/2026.2/8173m/sub_cp2k_2026.2_8173m.sh
检查资源和输入文件后提交：sbatch sub_cp2k_2026.2_8173m.sh
 YSKIT · 鸢算科技


 ========================== CP2K 2026.2 · 选择操作 ==========================
 (1) 复制 Slurm 脚本                    (2) 查看模块加载命令

 (0) 返回上一级                          (q) 退出 yskit
 已复制：~/work/cp2k-demo/sub_cp2k_2026.2_8173m.sh
 来源：/public/slurm_scripts/hs_user/cp2k/2026.2/8173m/sub_cp2k_2026.2_8173m.
 sh
 检查资源和输入文件后提交：sbatch sub_cp2k_2026.2_8173m.sh

请选择：q

已退出。
```

复制后检查脚本。模板文件名和命令里的输入名必须与实际文件一致。下面是此次复制得到的完整脚本。

```bash
cat sub_cp2k_2026.2_8173m.sh
```

```bash
#!/bin/bash
#SBATCH --job-name=cp2k
#SBATCH --partition=cpu-8173m
#SBATCH --nodes=1
#SBATCH --ntasks=28
#SBATCH --cpus-per-task=2
#SBATCH --output=%j.out

module load cp2k/2026.2-8173m || exit $?
export OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK}"
export OMP_PLACES=cores
export OMP_PROC_BIND=close
export I_MPI_PIN_DOMAIN=omp

mpirun -np "${SLURM_NTASKS}" "${CP2K_ROOT}/bin/cp2k.psmp" -i input.inp -o cp2k.out
```

这个模板申请一台 8173M 节点，用 28 个 MPI 进程、每进程 2 个 OpenMP 线程，读取 `input.inp`，把程序输出写到 `cp2k.out`。有自己的输入后按下面的顺序检查、提交和查询。第一条命令应列出你的输入文件。

```bash
ls -l input.inp
bash -n sub_cp2k_2026.2_8173m.sh
jobid=$(sbatch --parsable sub_cp2k_2026.2_8173m.sh)
echo "$jobid"
squeue -j "$jobid"
sacct -j "$jobid" -X --format=JobID,Partition,State,Elapsed,ExitCode
tail -n 20 cp2k.out
```

选 GPU、扩展功能或其他版本时，重新选择对应模板。同名脚本已存在时，yskit 会提示“未复制”，可以另建算例目录或先把自己的旧脚本改名。[slurm使用指南](manage-work.md)

### 在菜单中查找其他模板

输入 `yskit`，选择 **CP2K → 2026.2 → 复制 Slurm 脚本**。再选择用户类型和计算平台。只想查看可选模板时，在选择具体脚本前按 `0` 返回。复制完成后按 `q` 退出，用 `cat` 查看脚本里的 `#SBATCH --partition` 和输入文件名。

## 4. 查询模块命令，让 VASPKIT 在新终端可用

只想使用一次时，进入「其他工具 → VASPKIT → 1.5.1 → 查看模块加载命令」。退出菜单，在当前终端执行所显示的命令：

```bash
module load vaspkit/1.5.1
command -v vaspkit
vaspkit
```

希望以后打开 Bash 就能使用 VASPKIT 时，输入 `yskit`，进入「其他工具 → VASPKIT → 1.5.1」，选择「设为个人默认」。按提示确认后选择「查看个人默认」。这一操作会更新本人的 `~/.bashrc`。

退出菜单，新开登录终端验证。

```bash
command -v vaspkit
vaspkit
```

要恢复原来的加载方式，再输入 `yskit`，回到同一版本菜单选择「取消个人默认」，重新登录后生效。VASPKIT 自身的 `~/.vaspkit` 配置与 Bash 默认环境是两项设置。

## 5. 配置 ATAT，或安装 Gaussian 到个人目录

**ATAT**。输入 `yskit` 后选择「其他工具 → ATAT → 3.52 → 初始化个人配置」。已有文件会保留。按 `q` 返回终端后检查生成的文件。

```bash
yskit
ls -l ~/.atat.rc ~/.ezvasp.rc
cat ~/.atat.rc ~/.ezvasp.rc
```

**Gaussian**。进入自己的工作目录，选择「Gaussian → 16-C.01 → 安装到个人目录」，确认安装位置。以下命令使用推荐目录，需要本人有相应软件使用权限和至少 20 GiB 可用空间。

```bash
mkdir -p ~/work/gaussian-first
cd ~/work/gaussian-first
yskit
```

选择「Gaussian → 16-C.01 → 安装到个人目录」，确认安装目录后等待完成。按 `q` 退出，再检查和提交脚本。

```bash
cat sub_gaussian_8173m.sh
ls -l sub_gaussian_8173m.sh gaussian_example.gjf README.gaussian.md
cat gaussian_example.gjf
bash -n sub_gaussian_8173m.sh
sbatch sub_gaussian_8173m.sh gaussian_example.gjf
squeue -u "$USER"
```

程序位于 `~/software/gaussian/16-C.01-avx/g16`，个人环境在 `~/.config/yskit/gaussian/env.sh`。示例为 56 线程单节点作业，scratch 由脚本在计算节点本地创建。作业结束后在算例目录检查日志结尾。若曾删除个人安装目录，可在原目录重新运行安装并检查。

```bash
tail -n 12 gaussian_example.log
source ~/.config/yskit/gaussian/env.sh
formchk gaussian_example.chk gaussian_example.fchk
```

## 6. 估算 VASP 每张 GPU 的显存

在含 VASP 输入文件的目录中打开菜单。

```bash
ls INCAR POSCAR POTCAR KPOINTS
yskit
```

在「第一性原理计算」下选择 **VASP → 所用版本 → GPU 显存估算**。选择 GPU 型号、卡数和程序。例如，使用 4 张核时 V100 时选「V100 16G → 4卡，每卡1MPI → 按输入判断 std / ncl」。使用 Γ 单点专用程序时改选「Gamma 单点 gam」。

看报告中占用最高的一张卡的估算值、工程范围和建议空闲显存。估算只读取输入文件，不会启动 VASP 或申请资源。改变卡数后可回到菜单重新估算。[不同卡数的估算实录](https://yuansuan.top/docs/yskit-menu-workflows/)

## 7. 生成和提交 VASP 分段能带

在含 POSCAR 的总目录输入 `yskit`。选择 **VASP → 6.6.1 → 分段能带工作流 → 第一步：生成能带路径**。以三维晶体为例，选择 VASPKIT 1.5.1、三维体材料，使用当前目录，输出目录保留默认的 `band-kpath`。退出菜单后查看路径。

```bash
cat band-kpath/KPATH.in
```

按工具提示使用匹配的晶胞，通过 Slurm 完成静态 SCF。假设结果放在 `scf` 目录。回到总目录执行以下命令。

```bash
ls scf/{INCAR,POSCAR,POTCAR,KPOINTS,CHGCAR,OUTCAR,DOSCAR}
yskit
```

再次选择 **VASP → 与 SCF 相同的版本 → 分段能带工作流 → 第二步：用已完成的SCF生成分段任务**。指定 `scf` 和 `band-kpath/KPATH.in`，按用户类型、计算平台和卡数选择资源，预览后确认。退出菜单，进入生成的工作流目录。

```bash
cd bands-workflow
cat run.sh
sbatch run.sh
squeue -u "$USER"
```

查看进度时，在总目录输入 `yskit`，回到同一版本的「分段能带工作流」，选择「查看已有工作流状态」，填入 `bands-workflow`。所有分段完成后，在 `bands-workflow` 目录执行以下命令。

```bash
bash extract.sh
ls -l merged
```

一个作业会顺序计算各段。中断后先确认旧作业已结束，再在原目录重新提交，已完成的段会跳过。详见[分段能带完整指南](https://yuansuan.top/docs/vasp-bands/)。

## 8. 配置 DP-GEN 的训练、探索和标注阶段

在最终工作目录生成配置，之后保持目录位置。输入 `yskit`，选择「DP-GEN → 版本 → 生成 DP-GEN 配置与运行脚本」，先选用户类型，再依次选 DeePMD-kit 训练版本、后端和节点，LAMMPS 探索版本、节点、构建和卡数，最后选 VASP 标注的版本、类型、节点和资源。预览中每一行都应与计划使用的模型和分区一致。

```bash
mkdir -p ~/work/dpgen-demo
cd ~/work/dpgen-demo
yskit
```

以下是一次从选择到生成文件的完整交互记录。目录统一写成 `~/work/dpgen-demo`。此组合使用 CPU 训练、单张 P100 探索、CPU 标注。实际使用前按自己的模型和可用分区选择。

```text
 YSKIT · 鸢算科技

 生成到：~/work/dpgen-demo

 ============================ DP-GEN · 用户类型 =============================
 (1) 核时用户                            (2) 套餐用户

 (0) 返回上一级                          (q) 退出 yskit

请选择：1
 YSKIT · 鸢算科技

 生成到：~/work/dpgen-demo
 用户类型：核时用户

 ========================== DeePMD-kit 训练 · 版本 ==========================
 (1) 3.2.0                              (2) 3.1.3
 (3) 3.0.1                              (4) 3.0.0rc0
 (5) 2.2.11

 (0) 返回上一级                          (q) 退出 yskit

请选择：1
 YSKIT · 鸢算科技

 生成到：~/work/dpgen-demo
 用户类型：核时用户
 DeePMD-kit：3.2.0 · 

 ========================== DeePMD-kit 训练 · 后端 ==========================
 (1) PyTorch                           (2) TensorFlow

 (0) 返回上一级                          (q) 退出 yskit

请选择：1
 YSKIT · 鸢算科技

 生成到：~/work/dpgen-demo
 用户类型：核时用户
 DeePMD-kit：3.2.0 · pytorch
 DeePMD-kit GPU训练：单卡、1进程、2CPU；CPU训练：1进程、56CPU

 ========================== DeePMD-kit 训练 · 节点 ==========================
 (1) 8173m CPU                           (2) P100 16GB
 (3) V100 16GB

 (0) 返回上一级                          (q) 退出 yskit

请选择：1
 YSKIT · 鸢算科技

 生成到：~/work/dpgen-demo
 用户类型：核时用户
 DeePMD-kit：3.2.0 · pytorch
 列出编入所选 DeePMD-kit 版本的配套 LAMMPS 构建

 ============================ LAMMPS 探索 · 版本 ============================
 (1) 22Jul2025_update6

 (0) 返回上一级                          (q) 退出 yskit

请选择：1
 YSKIT · 鸢算科技

 生成到：~/work/dpgen-demo
 用户类型：核时用户
 DeePMD-kit：3.2.0 · pytorch

 ============================ LAMMPS 探索 · 节点 ============================
 (1) P100 16GB                           (2) V100 16GB

 (0) 返回上一级                          (q) 退出 yskit

请选择：1
 YSKIT · 鸢算科技

 生成到：~/work/dpgen-demo
 用户类型：核时用户
 DeePMD-kit：3.2.0 · pytorch

 ============================ LAMMPS 探索 · 构建 ============================
 (1) GPU                               (2) KOKKOS

 (0) 返回上一级                          (q) 退出 yskit

请选择：1
 YSKIT · 鸢算科技

 生成到：~/work/dpgen-demo
 用户类型：核时用户
 DeePMD-kit：3.2.0 · pytorch

 ========================= LAMMPS 探索 · 每任务GPU ==========================
 (1) 1 张GPU，1 个MPI进程                (2) 2 张GPU，2 个MPI进程
 (3) 3 张GPU，3 个MPI进程                (4) 4 张GPU，4 个MPI进程
 (5) 5 张GPU，5 个MPI进程                (6) 6 张GPU，6 个MPI进程
 (7) 7 张GPU，7 个MPI进程                (8) 8 张GPU，8 个MPI进程

 (0) 返回上一级                          (q) 退出 yskit

请选择：1
 YSKIT · 鸢算科技

 生成到：~/work/dpgen-demo
 用户类型：核时用户
 DeePMD-kit：3.2.0 · pytorch

 ============================= VASP 标注 · 版本 =============================
 (1) 6.6.1                               (2) 6.5.1
 (3) 6.4.3                               (4) 6.4.2
 (5) 6.3.2                               (6) 5.4.4

 (0) 返回上一级                          (q) 退出 yskit

请选择：1
 YSKIT · 鸢算科技

 生成到：~/work/dpgen-demo
 用户类型：核时用户
 DeePMD-kit：3.2.0 · pytorch

 ============================= VASP 标注 · 类型 =============================
 (1) 普通版                               (2) VTST
 (3) optcell                              (4) VASPsol
 (5) Wannier90

 (0) 返回上一级                          (q) 退出 yskit

请选择：1
 YSKIT · 鸢算科技

 生成到：~/work/dpgen-demo
 用户类型：核时用户
 DeePMD-kit：3.2.0 · pytorch

 ============================= VASP 标注 · 节点 =============================
 (1) 8173m CPU                           (2) P100 16GB
 (3) V100 16GB

 (0) 返回上一级                          (q) 退出 yskit

请选择：1
 YSKIT · 鸢算科技

 生成到：~/work/dpgen-demo
 用户类型：核时用户
 DeePMD-kit：3.2.0 · pytorch

 ========================== VASP 标注 · 每任务资源 ==========================
 (1) 56 MPI × 1 CPU，整节点

 (0) 返回上一级                          (q) 退出 yskit

请选择：1
 YSKIT · 鸢算科技

 生成到：~/work/dpgen-demo
 DeePMD-kit 后端：pytorch
 DeePMD-kit 训练：deepmd-kit/3.2.0 · cpu-8173m · 0GPU
 LAMMPS 探索：lammps/22Jul2025_update6-deepmd-3.2.0-source-p100-gpu · gpu-8p1
 00-hs · 1GPU
 VASP 标注：vasp/6.6.1-8173m · cpu-8173m · 0GPU

 ============================ DP-GEN · 配置预览 =============================
 (1) 生成配置与运行脚本                         (2) 取消

 (0) 返回上一级                          (q) 退出 yskit

请选择：1
已生成 DP-GEN 工作流：~/work/dpgen-demo
准备 param.json 后：python3 configure.py
检查配置后启动：bash run.sh
使用说明：README.dpgen.md
```

```bash
ls -1
ls -1 launchers
cat machine.json
cat yskit-dpgen.json
```

生成 `machine.json`、`yskit-dpgen.json`、`configure.py`、`run.sh`、`README.dpgen.md` 和 `launchers/`。还要按自己的研究体系准备完整的 `param.json`、初始结构、势函数及标注输入。在已准备好这些输入的工作目录执行：

```bash
python3 configure.py
python3 configure.py --check
bash run.sh
```

这里的 `run.sh` 是 DP-GEN 工作流控制入口。三个阶段按生成的 `machine.json` 向 Slurm 提交计算。更换版本或后端时另建工作目录重新生成，避免新配置混入已运行的工作流。

## 9. 菜单速查

在算例目录输入一次 `yskit`，按软件名称前的编号进入。按 `0` 返回，按 `q` 退出。

| 想做什么 | 在首页选择 |
|---|---|
| 查余额、套餐和存储 | 查询本人账户状态 |
| 复制提交脚本 | 软件名称 → 版本 → 复制 Slurm 脚本 → 用户类型 → 平台 |
| 安装 Gaussian | Gaussian → 16-C.01 → 安装到个人目录 |
| 配置 VASPKIT | 其他工具 → VASPKIT → 版本 → 设为个人默认 |
| 估算显存或分段计算 | VASP → 版本 → GPU 显存估算或分段能带工作流 |
| 生成一代 DP-GEN 配置 | DP-GEN → 版本 → 生成 DP-GEN 配置与运行脚本 |
| 生成 [DPGEN2 工作流](https://yuansuan.top/docs/dpgen2-active-learning/) | DPGEN2 → 0.1.0 → 生成主动学习工作流 |

加载和切换软件环境的方法见 [module 使用指南](module.md)。

## yskill

**yskill** 是给 AI 助手阅读的鸢算集群使用指南。它可以根据你的账号类型、软件和算例，解释怎样选分区、复制脚本、读排队原因和试算并行参数。本安装包内的 8 篇新手文档、MobaXterm 和门户截图均可离线查看。余额、套餐有效期和作业状态请查本人当前的门户、`yskit` 中的「查询本人账户状态」或 Slurm 输出。

[下载 yskill 安装包（ZIP）](https://github.com/gino981209/yskill/releases/latest/download/yskill.zip) · [版本说明与 SHA-256 校验文件](https://github.com/gino981209/yskill/releases/latest)

在集群上登录 login01 后，运行以下命令。新开的 Codex 会话可以直接使用公共版。

```bash
module load codex
codex
```

在对话中输入 `$yskill 我的作业一直在排队，先查什么？`，或 `$yskill 我有一个 water.gjf，怎样用 Gaussian 提交？`。需要向技术支持说明所用版本时，在登录节点另开终端执行：

```bash
python3 /etc/codex/skills/yskill/scripts/lookup.py --version
```

在自己的电脑上使用时，下载并解压 ZIP，把包含 `SKILL.md` 的整个 `yskill` 文件夹放入客户端的技能目录，重新打开会话。也可以直接打开 `references/handbook/index.md` 阅读。查个人安装的版本，可打开 `SKILL.md` 查看开头的 `metadata.version`。
