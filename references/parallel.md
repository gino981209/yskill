# CP2K、LAMMPS、GROMACS 的并行试算

按用户类型用 lookup.py software 找所选版本和硬件的模板，用 yskit 复制，再用 cat 看脚本全文。R×T 表示 MPI 进程数 × 每进程 OpenMP 线程数。每组在独立目录，从相同输入和初态计算相同步数。

## CP2K

**CPU**　2026.2 的 8173M 模板是 28×2，模块 cp2k/2026.2-8173m。cp2k.psmp 读 input.inp，写 cp2k.out。固定 56 核先试 56×1、28×2、14×4，在各副本修改 --ntasks 和 --cpus-per-task，保留 OMP_NUM_THREADS 跟随 Slurm 及原 MPI 的绑核设置。坐标、基组、势、网格、SCF、起始波函数和输出频率保持相同。MPI 进程多时分别检查每 rank 的数据复制开销与内存。

**GPU**　2026.2 核时模板默认单卡 1×2。同一张卡先比 1×2 与 1×4（如可分配），再在 2 或 4 卡上从每卡 1 MPI 开始。四卡 4×4 需要 4 张卡和 16 个 CPU 核。同步修改 --gres、--ntasks、--cpus-per-task，保留模板的 MPI 绑核和线程设置。读取分区实际 CPU/卡约束。同卡多 MPI 会共享显存，先确认基线。同一 Quickstep 方法下区分普通 DFT 与混合泛函、传统 HFX 与 RI-HFX，对照程序实际启用的 DBCSR、GRID 等后端和各步骤时间。[CP2K GPU 参数](https://yuansuan.top/docs/cp2k-gpu-parameters/)

~~~bash
cat sub_cp2k_2026.2_8173m.sh
vim sub_cp2k_2026.2_8173m.sh
sbatch sub_cp2k_2026.2_8173m.sh
~~~

以套餐用户的四张 P100 为例，先用 yskit status 确认本人有效套餐尚可用 4 卡，复制 tc_user 下 CP2K 2026.2 的 P100 脚本 sub_cp2k_2026.2_p100.sh。保留 --partition=gpu-8p100-tc、cp2k/2026.2-p100、线程变量和原 mpirun 绑核行，修改 --gres=gpu:p100-16g:4、--ntasks=4。同一算例先设 --cpus-per-task=2，再在独立目录试 4（共 16 CPU），分别 sbatch 提交。可串行完成两组以适配四卡套餐上限。历史 96 原子 PBE 在四张 P100、4×2 的时间为 52.872 秒，4×4 的收益需要用实际输入测。公开验收记录在 /public/slurm_scripts/tc_user/cp2k/2026.2/VALIDATION.md。

完成后读 cp2k.out 的 SCF 迭代、ENERGY、TIMING 表中 CP2K 总时间及 PROGRAM ENDED AT。核对 Slurm 退出码和内存。本站 water64 算例 8173M 为 84.755 秒，V100 16 GB 单卡为 211.28 秒。客户的基组、网格、求解器会改变瓶颈，先用真实输入测试。[CP2K CPU/GPU 实测](https://yuansuan.top/docs/compute-bench-cp2k/)

## LAMMPS

先读 in.lammps（或脚本 INPUT）中的 units、atom_style、pair_style、kspace_style、势文件和 fixes，核对所选构建是否支持。常规 GPU 包、KOKKOS 以及 LAMMPS-DeePMD、PLUMED 集成版本分开选。用同一个平衡结构或 restart，固定步数、截断、热浴、输出间隔，至少覆盖若干邻居重建周期。CPU 有 OpenMP 样式时可试 56×1、28×2、14×4，同时检查 OMP_NUM_THREADS 和 -sf omp/-pk omp。没有线程加速的样式优先试 MPI。

| 对照 | Slurm 分配 | 程序中要改的设置 |
|---|---|---|
| 传统 GPU 包单卡 | 同一 GPU 依次试 1、2、4 MPI，每 rank 1 CPU | -sf gpu -pk gpu 1。30Sep2026 模板原来以 SLURM_NTASKS 填卡数，进程数与卡数不同时必须改 |
| KOKKOS 单卡 | 先 1×1，同条件与 GPU 包比较 | 用配套模块、-k on g 1 -sf kk，保留模板通讯设置。newton 和全/半邻居表取决于势与样式 |
| 单节点 2/4 卡 | 从每卡 1 rank 起，固定卡数再扫 MPI | -pk gpu N 或 -k on g N 的 N 是每节点 GPU 数 |

例如核时用户在一张 V100 测四进程，将 30Sep2026 GPU 包模板改为 --ntasks=4、--cpus-per-task=1，保持 --gres=gpu:v100-16g:1。在该作业脚本内用下面一行替换原启动行。

~~~bash
mpirun -np "$SLURM_NTASKS" "$LAMMPS_BIN" -sf gpu -pk gpu 1 -in "$INPUT"
~~~

在 log.lammps 找 Loop time、步数、Performance、Pair、Kspace、Neigh、Comm 所占时间。固定原子数与步数可比步/秒和总墙时。多卡域分解太小、长程求和或未加速样式都可能拖慢。核对能量、邻居警告与轨迹统计后再选生产配置。[LAMMPS 参数](https://yuansuan.top/docs/lammps-parameters/) · [本集群 LAMMPS 实测](https://yuansuan.top/docs/lammps-performance/)

## GROMACS

先准备相同 md.tpr。若需生成，按真实输入在匹配的 gmx 环境执行 gmx grompp -f md.mdp -c start.gro -p topol.top -o md.tpr，提供所需拓扑、索引和约束文件。每个目录使用同一 TPR 和同等起始状态及独立的 -deffnm。固定步数、时间步长、截断、约束、输出频率、精度和 PLUMED 偏置。

| 构建 | 起点与变更 |
|---|---|
| 8173M 的 gmx thread-MPI | 2026.4 模板 1 个 Slurm task、56 CPU，以 -nt 56 自动分解。测指定布局时将 -nt 替换成 -ntmpi 7 -ntomp 8，或 14 和 4，保持总核数 56。直接启动一份 gmx mdrun |
| V100 的 gmx thread-MPI | 单卡模板 1 task、4 CPU，内部 1×4。试 2×2 时将 -ntmpi 改 2、-ntomp 改 2，并把 OMP_NUM_THREADS 改 2 或取消冲突，仍只启动一份 gmx。固定布局分别试 -pme cpu/gpu，用 md.log 确认实际卸载 |
| 外部 MPI 的 gmx_mpi | 用对应模板与 mpirun。CPU mpi-plumed 模板是 7×8，进程数由 Slurm 与 mpirun 指定，只传 -ntomp，启用 PLUMED 时提供 plumed.dat。若只有 md.tpr 且本来就是无偏置 MD，从外部 MPI 模板启动行删除 -plumed 和紧随的 "$PLUMED_INPUT"。若生产计算需要偏置，应先取得原 plumed.dat 及其依赖。外部 MPI 不加 -ntmpi |
| 多卡 | 从每卡一 rank 起，核对 PP/PME 分配及 GPU 映射。在算法与构建支持时试单独 PME rank（-npme 1），固定布局再测 CPU/GPU PME。不能运行的配置记下原因 |

读 md.log 的 Performance（ns/day，越大越快），同时看实际 ranks/threads、PP/PME、域负载和卡映射。核对能量、温度、约束警告。本集群 adh-vsites-1 在 V100 16 GB 上 1、2、4、8 卡分别为 92.153、69.919、121.29、196.96 ns/day。双卡比单卡慢。衡量同一段轨迹的费用还要乘卡数。[GROMACS 并行布局](https://yuansuan.top/docs/gromacs-parallel-layout-practical/) · [PME 与多卡实测](https://yuansuan.top/docs/compute-bench-gromacs/)
