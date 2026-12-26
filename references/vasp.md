# 用自己的 VASP 输入找加速参数

查看用户指定的 INCAR、POSCAR、KPOINTS（使用 KSPACING 时可无此文件）以及已有的 OUTCAR。记录实际 NKPTS、NBANDS、原子数、ENCUT、计算方法、磁性及是否读取 WAVECAR。3×3×3 网格有 27 个原始格点，经对称性处理后实际数可能更少。优先取 OUTCAR 中的 NKPTS。只有输入且不确定时，先做一次短基线。用户授权文件只在本人目录使用。

## CPU 单节点

6.6.1 的 8173M 普通版模板启动 56 MPI × 1 线程。普通单体系纯 MPI 的进程数 = KPAR × NCORE × 带并行组数。组内进程数应能被 NCORE 整除。NCORE 指几个 MPI 进程共同处理一个轨道，OpenMP 线程数另算。删除旧 NPAR，避免覆盖预期 NCORE。Γ 单点固定 KPAR=1，可试 NCORE=4、7、14。多 k 点先固定一个共同合法的 NCORE 比 KPAR=1、2、4，然后在较快的 KPAR 下调 NCORE。例如 56 MPI、KPAR=4 时组内 14 进程，可试 2、7、14。KPAR 不超过实际 k 点且整除 MPI 数。不能均分 k 点时比较实际时间，尤其在 k 点很多时。IMAGES（如 NEB）、杂化泛函、GW 等先按算法及每图像资源核对，不能直接套普通单体系候选。使用 OpenMP 构建时 VASP 的 NCORE 行为不同，单独测试。[本集群六种规模 CPU 扫描](https://yuansuan.top/docs/vasp-cpu-parameters/) · [VASP NCORE](https://vasp.at/wiki/NCORE)

## CP-VASP 恒电势 GPU 版

6.4.2 的 CP-VASP v2 OpenACC r3 使用经典 VASPsol。VASP 6.3.2 的 CPU CP-VASP 使用 VASPsol++，两套溶剂模型的输入和电势参照需要分别确定。

| 用户类型 | P100 | V100 |
|---|---|---|
| 核时 | `gpu-8p100-hs`，`--gres=gpu:p100-16g:1` | `gpu-8v100-16g-hs`，`--gres=gpu:v100-16g:1` |
| 套餐 | `gpu-8p100-tc`，`--gres=gpu:p100-16g:1` | `gpu-8v100-32g-tc`，`--gres=gpu:v100-32g:1` |

P100 用 `vasp/6.4.2-p100-cpvasp`，V100 用 `vasp/6.4.2-v100-cpvasp`。在算例目录用 yskit 选择「第一性原理计算 → VASP → 6.4.2 → 复制 Slurm 脚本 → 用户类型 → CP-VASP → p100 或 v100」。用 `cat sub_cpvasp_6.4.2_v100.sh` 查看 V100 脚本，再用 `sbatch sub_cpvasp_6.4.2_v100.sh` 提交。P100 脚本是 `sub_cpvasp_6.4.2_p100.sh`。

保留模板的单节点、单卡、1 MPI 进程与 1 线程，程序为 `vasp_std`。这套配置用 `KPAR=1`、`NCORE=1`。实际计算时查看 INCAR 中的 `LSOL`、`LCEP`、`NESCHEME`、`TARGETMU` 和 `FERMICONVERGE`。经典溶剂恒电势用 `LSOL=.TRUE.`、`LCEP=.TRUE.`，`TARGETMU` 由本人体系标定。在输出的 `CPM-ion` 核对更新后的电子数、修正化学势和目标值。修正化学势的参照为 `E-fermi + FERMI_SHIFT`，`CPM-ion` 已经给出修正值。

P100 与 V100 16 GB 的单卡静态和短程动力学已有实测。V100 32 GB 套餐使用同一 V100 构建及对应的套餐分区模板。下面的多卡调参方法适用于经过多卡验证的 VASP 构建，CP-VASP 6.4.2 的公共模板按上面单卡设置使用。

## VASP 6.6.1 在 V100 32 GB 上的 CPU 配核

在 `gpu-8v100-32g-tc` 用普通版 `vasp/6.6.1-v100`，每卡 1 个 MPI 进程。公共脚本的单卡起始配置是每卡 1 核。下表根据四种硅体系的 `LOOP+` 实时对照，取平均表现接近最快且较省 CPU 的试算起点。

| 卡数 | `--ntasks` | `--cpus-per-task` | 总 CPU 核数 |
|---|---|---|---|
| 1 | 1 | 2 | 2 |
| 2 | 2 | 4 | 8 |
| 4 | 4 | 2 | 8 |

例如两卡在脚本副本中同步设置以下三行，保留模板用 `SLURM_CPUS_PER_TASK` 设置 `OMP_NUM_THREADS` 的逻辑。

```bash
#SBATCH --gres=gpu:v100-32g:2
#SBATCH --ntasks=2
#SBATCH --cpus-per-task=4
```

小体系可能几乎不受益。Si216 双卡从每卡 1 核增至 4 核，计时从 264.39 秒降至 235.19 秒。Si64 四卡每卡 1 核时，原脚本、按卡绑核、绑核并优先本地内存的中位数分别为 34.63、33.32、32.71 秒。试算先保留模板启动行，再在副本里单独对照绑核。按实际分配的 CPU 集合与 GPU 拓扑选核，勿硬编码其他作业的核号。P100、V100 16 GB、8 卡及 CP-VASP 需要单独测试。

## GPU 调参

单节点每卡 1 个 MPI 进程，--ntasks 与 --gres 的卡数同改，保留该版本启动器和绑核方式。NCORE=1，清除 NPAR。Γ 单点固定 KPAR=1。选择支持对应方法的可执行文件，不能仅凭 NKPTS=1 将非 Γ 点改用 vasp_gam。多 k 点固定 NSIM=32 比较合法 KPAR，再分别在前两组试 NSIM=8、16、32、64。NSIM 改变批处理和显存用量，遇到显存不足先缩小 NSIM 并记录。先单卡，再视规模、订购上限与预算试 2、4 卡。P100 与 V100 分别测。固定物理参数，检查实际 NBANDS 有无因并行分组被程序补齐。[本集群 GPU 参数扫描](https://yuansuan.top/docs/vasp-gpu-parameters/) · [VASP KPAR](https://vasp.at/wiki/KPAR) · [VASP NSIM](https://vasp.at/wiki/NSIM)

~~~bash
# 在个人电脑上，把 Y 改为包含 SKILL.md 的实际目录
Y=/etc/codex/skills/yskill
python3 "$Y/scripts/vasp_plan.py" --backend cpu --ranks 56 --outcar OUTCAR
python3 "$Y/scripts/vasp_plan.py" --backend gpu --ranks 4 --outcar OUTCAR
python3 "$Y/scripts/vasp_plan.py" --backend gpu --ranks 4 --outcar OUTCAR --kpar 2
~~~

第三条仅在 KPAR=2 合法时使用。这个命令只列候选。

## 一次实际操作

以核时用户、普通 VASP 6.6.1、至少两个实际 k 点的 V100 双卡常规 SCF 为例。在用户自己的测试父目录准备一份 clean 基线子目录，内含所需输入及引用文件。排除历史结果或给每组相同初态。在 clean 中执行 yskit，选择 VASP、普通 6.6.1、复制 Slurm 脚本、核时用户/V100。以下使用两个尚不存在的目录名。

~~~bash
mkdir k1-s32 k2-s32
cp -a clean/. k1-s32/
cp -a clean/. k2-s32/
cd k1-s32
cat sub_vasp.6.6.1_v100.sh
vim sub_vasp.6.6.1_v100.sh
vim INCAR
sbatch sub_vasp.6.6.1_v100.sh
cd ../k2-s32
vim sub_vasp.6.6.1_v100.sh
vim INCAR
sbatch sub_vasp.6.6.1_v100.sh
squeue -u "$USER"
~~~

两个脚本均设 #SBATCH --ntasks=2、#SBATCH --gres=gpu:v100-16g:2，保留核时分区及相同每进程线程数。两个 INCAR 均设 NSIM = 32、NCORE = 1，各保留一条 KPAR，第一组为 1，第二组为 2。CPU 案例改用 sub_vasp_6.6.1_8173m.sh，按 CPU 分组修改 INCAR。套餐 GPU 用对应 tc 模板与实际订购型号。

作业完成后，在各组中打开 OUTCAR。开头核对 distrk、distr、NKPTS 和 NBANDS，末尾读 Elapsed time (sec)，再看 OSZICAR 的电子步数、能量和收敛情况。做离子步测试可另统计相同步数的 LOOP+ 行 real time。只比电子步则取同一窗口的 LOOP real。两者和 Slurm 计费墙时分别报告。本站 Si63 空位 k333、双 V100 16 GB 将 KPAR 从 1 改成 2，程序时间从 38.07 秒降至 28.275 秒。另一组密网格 64 原子八卡测试，P100 最快已测 KPAR/NSIM 为 8/16，V100 为 4/16。具体体系以自己的输出为准。[Si63 与多卡效率](https://yuansuan.top/docs/compute-bench-vasp/)

## CP-VASP 6.4.2 的单卡对照

Cu(111) 168 原子恒电势单点，同一输入、单次冷启动，不计排队。CPU 独占 8173M 节点，实际用 28 MPI。GPU 各一张 16 GB 卡，1 MPI。

| 平台 | SCF 步数 | 第 10～19 步中位时间 | 程序总耗时 | 相对 CPU 总速度 |
|---|---:|---:|---:|---:|
| CPU | 400 | 63.071 秒 | 13116.79 秒 | 1.00× |
| P100 | 838 | 39.728 秒 | 19427.21 秒 | 0.68× |
| V100 | 720 | 25.792 秒 | 10583.43 秒 | 1.24× |

V100 单步快 2.45 倍，完成整项计算快 1.24 倍。P100 单步快 1.59 倍，但迭代更多，整项计算反而更慢。判断自己的体系时，固定目标电势、收敛阈值和起始条件，分别看最终电势、迭代次数和总耗时。不能据此推算 56 MPI、多卡或其他体系速度。
