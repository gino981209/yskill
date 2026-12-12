# 在用户自己的输入上做性能对照

1. **先定义比较目标。** 记录软件构建、物理方法、原子/网格/k 点/步数、使用的势或模型、MPI 及硬件，确认最快完成、最低核时或显存可容纳哪个优先。先看旧作业的实际运行时间、内存和日志。用同一输入的一次短试算估算总预算，列候选再提交。
2. **复制到独立目录。** 原始算例只读。每一组有独立的输入、脚本、stdout 和输出前缀。赝势和用户授权文件只在本人目录引用。对照一律冷启动，或者从同一只读检查点各复制一份。不要让上一轮生成的 WAVECAR、restart、checkpoint、轨迹前缀被下一轮自动复用。长 MD 可从同一平衡状态截取足以稳定计时的相同步数。电子结构缩短离子步时保留原方法、基组、网格、泛函、精度和算法，并观察电子迭代数是否可比。
3. **固定资源再扫并行。** 软件分篇中的 R×T 表示 MPI 进程数 × 每进程 OpenMP 线程数。 单节点外部 MPI 请求 `--ntasks=R`、`--cpus-per-task=T`，设置 `OMP_NUM_THREADS=T` 或依软件输入设置。R×T 不超过实际申请的核。多节点明确每节点 ranks，每个节点的 ranks×T 都要能放下。只申请一张 GPU 而启动多个相同单卡程序通常会互抢。thread-MPI、单进程 GPU 和程序自身的进程启动器见软件分篇。不要硬编码物理 GPU 序号覆盖 Slurm 的 CUDA_VISIBLE_DEVICES。矩阵库线程要按模板控制，避免每个 MPI 进程重复占满全节点。CPU→GPU 的对照是整体方案比较。单测 MPI、OMP、PME 或后端时其余项保持一致。
4. **先缩小试算数量。** 先用一节点或一张卡挑 2–3 个布局，入选者再测 2/4 卡或更多节点。先确认模型支持与本人权限。最快两组可各重复 2–3 次，丢弃一致定义的预热段，报告中位数与波动。明显慢、显存不足、未收敛或程序回退到 CPU 的配置及时停止扩展。小任务可把多组依次放在同一份合法分配内，但不要并发争用相同核或 GPU。
5. **记录并作图。** 每次记 case、程序版本、节点类型、节点数、MPI、线程、卡数、参数、Slurm 作业号、退出状态、耗时/吞吐、步数和最基本的物理一致性（能量/力、温度等）。分别记录 sacct 的 Elapsed 与软件原生时间。作业内多组测量按各自计时，不能给每组重复套整个作业时长。固定相同工作量时，加速比 = 基线秒数 / 候选秒数，或候选吞吐 / 基线吞吐。相对并行效率 = 加速比 / 资源倍数。CPU 整节点与 GPU 单卡之间直接比较时间及核时。套餐 GPU 写卡·小时，核时计费表见集群使用指南。
6. **报告可复现的建议。** 给实际测试表，列最快与最低成本两组，标记失败/缺测，随结论给出可复制的脚本和输入改动。曲线接近、时间极短、仅一次或不同精度时，说明能分辨到什么程度。保留可复查输出。

## CPU 模板与实际并行度

`cpu-8173m` 按整节点每小时 56 核时计费。分配的核数、实际进程数和程序花在计算上的时间要分开看。在 login01 运行 `python3 /etc/codex/skills/yskill/scripts/lookup.py software wannier90 --user-type hs --cpu-layout` 查看模板，套餐用户改用 `tc`。查询的是公共模板，用户目录里的旧脚本可能不同。

1. 用 `cat` 查看用户实际提交的脚本。核对 `--ntasks` 或 `--ntasks-per-node`、`--cpus-per-task` 和启动行。1×56 可能是多线程，56×1 可能是 MPI。仅看 `sacct` 的 AllocCPUS 无法判断实际并行度。
2. 对照启动器如何使用 `SLURM_NTASKS`、`SLURM_CPUS_PER_TASK`。有的程序还依赖输入中的设置，如 Gaussian 的 `%NProcShared`、ORCA 的 `%pal nprocs` 和 REST 的 `num_threads`。AMSET 等外层多进程程序可限制每个进程的数学库线程为 1，避免嵌套并行。
3. 若脚本明确标注“串行入口”，先查同版本、同功能是否有 MPI 入口。例如 Wannier90 4.0.3 与 VASPBERRY 1.6.3 各有串行和并行选择。Hefei-NAMD 的 MPI 入口涉及不同版本，先确认算法。PLUMED 独立 driver 与 LAMMPS 联动的配置不同。给单进程程序套上 56 个 MPI 进程可能重复写同一文件。
4. [VASPKIT](vaspkit.md)、[Bader](bader.md)、[ASE](ase.md) 等可用各自的输入比较独立目录批处理。先按 1、2、4 个并发任务比较整批吞吐、内存与读写。核对每份输出。单个输入优先看程序日志里的进程、线程和墙时。对照 [RASPA3](raspa3.md)、[MatterSim](mattersim.md) 和 [MS](materials-studio.md) 的实测限制再选参数。

## 批量输入、模型推理和多阶段流程

- **独立输入**。在同一台已分配的 CPU 节点上，用同一批输入对比 1 和 4 个单进程 worker。每份输入有独立目录，限制每个子进程的 BLAS/OMP 线程，记录整批墙时与成功份数/秒。单个体系的耗时另记。[批处理实测](https://yuansuan.top/docs/compute-bench-batch/)
- **模型推理**。固定模型、精度、同批结构和输出项（能量、力、应力），记录 atoms/s 或 frames/s、显存及 CPU 线程数。先预热，GPU 计时前后同步设备。ASE calculator 可能直接返回同一结构的缓存结果，计时应使用不同真实帧或有控制的坐标变化。
- **声子和输运流程**。分别记录位移生成、每个位移力计算、力常数拟合和下游求解的耗时。各位移用独立目录，可用 Slurm 数组分发，遵守所在分区的并发限制。在相同网格和收敛条件下比较布局，改变网格时另做精度对照。

## 从计时数据画图

把每组结果整理为自己的 `timings.csv`，如列名为 `label,seconds`，各重复一行，在含 matplotlib 的环境画中位时间。若记录的是 ns/day 或原子步/秒，列名、纵轴单位和优劣方向一并更换。

```bash
module load ase/3.29.0
python - <<'PY'
import csv
from collections import defaultdict
from statistics import median
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
times = defaultdict(list)
with open("timings.csv", newline="") as src:
    for row in csv.DictReader(src):
        times[row["label"]].append(float(row["seconds"]))
fig, ax = plt.subplots(layout="constrained")
ax.bar(list(times), [median(vals) for vals in times.values()])
ax.set_ylabel("Wall time (s)")
ax.tick_params(axis="x", labelrotation=30)
fig.savefig("timings.png", dpi=160)
PY
```

查本站的 60 项软件与工作流基准、77 组可比配置：每条结论要指回具体输入。有些工具只有一个基准耗时或独立输入吞吐，不能据此宣称 CPU/GPU 加速。[实测总览及逐篇数据包](https://yuansuan.top/docs/compute-bench-overview/)
