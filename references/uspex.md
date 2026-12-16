# USPEX 结构搜索与弛豫

先核对版本和弛豫后端。输入和输出在不同版本间不可直接复用。用 `python3 /etc/codex/skills/yskill/scripts/lookup.py software uspex --match 26.5` 查本集群的模板。

| 用户要用的版本 | 查看帮助 | Slurm 入口 |
|---|---|---|
| 默认 10.6 | `module load uspex/10.6` 后 `USPEX -h` | `sbatch sub_uspex.sh`，沿用 [10.6 专题](https://yuansuan.top/docs/uspex-vasp-search/) |
| 26.5 | `module load uspex/26.5` 后 `uspex --help` | 下面的两种脚本。不要给 26.5 使用旧版的 `USPEX -r`。|

登录节点可以查看帮助、准备输入和提交作业。结构搜索请通过 Slurm。使用前确认本人和所在机构的许可覆盖当前用途，遵守 USPEX、所选模型及外部程序的使用与引用要求。商业用途或共享服务授权请联系 USPEX 开发团队。请勿对外分发程序、模型或授权赝势。

## 1. 先选版本

```bash
module load uspex/26.5
uspex --help
```

默认模块仍为 10.6。26.5 自带 Python 和 ASE 运行时，不需要 MATLAB、conda 或其他 MatterSim 模块。旧项目请继续加载 uspex/10.6，不混用运行参数和结果目录。

## 2. 快速运行内置势硅算例

在一个新目录中执行以下命令。DPA4 示例可将 mattersim 替换为 dpa4。

```bash
mkdir ~/uspex265-si
cd ~/uspex265-si
cp "$USPEX_ROOT/examples/mattersim/INPUT.txt" .
cat INPUT.txt
yskit
```

选择「其他工具 → USPEX → 26.5 → 复制 Slurm 脚本 → 用户类型 → 内置势 → 8173m」，复制后执行

```bash
cat sub_uspex_26.5_ase.sh
sbatch sub_uspex_26.5_ase.sh
squeue -u "$USER"
```

两个用户类型的 CPU 作业均按整节点核时扣费。示例采用 Si₂、一代，目标 4 个候选，仅验证流程。生成器可能跳过无效候选。abinitioCode 中 0 表示内置 ASE 弛豫。MatterSim 使用 1M，DPA4 使用 OMat24 nano。两种随包模型均走 CPU。用 vim INPUT.txt 调整体系、代数和候选并行数。示例在 CPU 节点上最多同时做 4 个弛豫，每个 2 核。改 coresPerJob 时也调整脚本的 OMP_NUM_THREADS，两者保持一致。numParallelCalcs × coresPerJob 不超过 56。不要为单个小候选盲目开 56 线程。

## 3. 外接 VASP 6.6.1

新建独立目录，复制示例后准备本人获授权的 Si 赝势文件。以下假设该文件在 ~/potentials/Si/POTCAR。

```bash
mkdir ~/uspex265-vasp
cd ~/uspex265-vasp
cp -r "$USPEX_ROOT/examples/vasp/." .
cp ~/potentials/Si/POTCAR Specific/POTCAR_Si
cat INPUT.txt
cat Specific/INCAR_1
yskit
```

选择同版本的 VASP 后端，再选 8173m、p100 或 v100。核时用户可选 P100 或 V100 16GB，套餐用户按订阅选 P100 或 V100 32GB。CPU 用 56 个 MPI 进程，GPU 用 1 张卡和 1 个 MPI 进程。确认分区和卡型后提交。

```bash
cat sub_uspex_26.5_vasp.sh
sbatch sub_uspex_26.5_vasp.sh
```

保持 whichCluster 为 -1，numParallelCalcs 为 1，commandExecutable 为 uspex-vasp。不要在 INPUT.txt 再写 sbatch。每个 VASP 阶段在 abinitioCode 里写一个 1，准备对应的 Specific/INCAR_1、INCAR_2 等，KresolStart 同步设置。每种元素需要自己的 Specific/POTCAR_元素名。示例的 ENCUT、NSW 和 k 点仅供通路检查，正式计算需要重新确定收敛条件。可在 uspex-vasp-作业号.log 中查 MPI 进程数和单卡卸载标志。

## 4. 结果和续算

```bash
cat results1/RELAXATION_STATUS.txt
cat results1/Individuals
cat results1/BESTIndividuals
cat results1/best_structure_POSCAR
```

查看 Successful、Failed 及能量列 energy，结合 USPEX_IS_DONE、作业日志和弛豫状态判断流程是否完成。保留 results1/uspex.sqlite 及工作目录。意外中断后，先确认旧作业已结束，再用原脚本追加 --resume results1。新建一轮可用 --new，已有结果目录保留。不同输入建议分目录。

```bash
sbatch sub_uspex_26.5_ase.sh --resume results1
```

上面是内置势的续算方式。VASP 续算换成原来的 VASP 脚本。请勿续算一个已经正常结束的演示作业。

官方手册 https://uspex-team.org/static/file/uspex_26.5_manual_english.pdf
使用条件 https://uspex-team.org/lab/uspex/downloads
引用信息见当前安装目录 CITATION.txt。

## 5. 试算和排错

- 评估内置势并行效率时，固定同一模型、起始候选、弛豫参数和线程数，先比较 numParallelCalcs 为 1、2、4。核对实际成功数、耗时与峰值内存。随机搜索的不同初始结构会影响耗时。
- 对照 VASP 的 CPU 和 GPU 时，使用相同结构和收敛条件，参考 [VASP 调优](vasp.md)。不要用不同模型的能量差评价硬件速度。先读 uspex-vasp-作业号.log，GPU 应有 Offloading initialized 和 1 GPUs detected。
- 若候选不全，区分生成阶段跳过的无效结构和弛豫失败。先看 results1/uspex.log、RELAXATION_STATUS.txt 以及作业号.out，再检查 Specific 中每个元素的 POTCAR 文件名、各阶段 INCAR 和授权。不要向外复制赝势。
- 已实测两条 CPU 内置势路线、VASP 6.6.1 的 8173m 和核时 P100、V100 16GB。套餐卡型提供对应模板，未用套餐资源做本轮实算。
