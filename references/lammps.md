# LAMMPS 并行试算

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
