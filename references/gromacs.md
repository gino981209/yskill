# GROMACS 并行试算

先准备相同 md.tpr。若需生成，按真实输入在匹配的 gmx 环境执行 gmx grompp -f md.mdp -c start.gro -p topol.top -o md.tpr，提供所需拓扑、索引和约束文件。每个目录使用同一 TPR 和同等起始状态及独立的 -deffnm。固定步数、时间步长、截断、约束、输出频率、精度和 PLUMED 偏置。

| 构建 | 起点与变更 |
|---|---|
| 8173M 的 gmx thread-MPI | 2026.4 模板 1 个 Slurm task、56 CPU，以 -nt 56 自动分解。测指定布局时将 -nt 替换成 -ntmpi 7 -ntomp 8，或 14 和 4，保持总核数 56。直接启动一份 gmx mdrun |
| V100 的 gmx thread-MPI | 单卡模板 1 task、4 CPU，内部 1×4。试 2×2 时将 -ntmpi 改 2、-ntomp 改 2，并把 OMP_NUM_THREADS 改 2 或取消冲突，仍只启动一份 gmx。固定布局分别试 -pme cpu/gpu，用运行日志确认实际卸载 |
| 外部 MPI 的 gmx_mpi | 用对应模板与 mpirun。CPU mpi-plumed 模板是 7×8，进程数由 Slurm 与 mpirun 指定，只传 -ntomp，启用 PLUMED 时提供 plumed.dat。若只有 md.tpr 且本来就是无偏置 MD，从外部 MPI 模板启动行删除 -plumed 和紧随的 "$PLUMED_INPUT"。若生产计算需要偏置，应先取得原 plumed.dat 及其依赖。外部 MPI 不加 -ntmpi |
| 多卡 | 从每卡一 rank 起，核对 PP/PME 分配及 GPU 映射。在算法与构建支持时试单独 PME rank（-npme 1），固定布局再测 CPU/GPU PME。不能运行的配置记下原因 |

默认模板设 `OUTPUT="md"`，读 `md.log`。若将 `-deffnm` 改成 `trial-7x8`，则读该组的 `trial-7x8.log`。比较日志中的 Performance（ns/day，越大越快），同时看实际 ranks/threads、PP/PME、域负载和卡映射。核对能量、温度、约束警告。本集群 adh-vsites-1 在 V100 16 GB 上 1、2、4、8 卡分别为 92.153、69.919、121.29、196.96 ns/day。双卡比单卡慢。衡量同一段轨迹的费用还要乘卡数。[GROMACS 并行布局](https://yuansuan.top/docs/gromacs-parallel-layout-practical/) · [PME 与多卡实测](https://yuansuan.top/docs/compute-bench-gromacs/)
