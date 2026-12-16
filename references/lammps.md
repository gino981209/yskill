# LAMMPS 并行试算

先问用户采用哪种势或功能、用什么硬件、属于核时还是套餐。在技能目录离线运行下例即可查到与集群 `yskit` → LAMMPS → 按势函数和硬件选脚本 同源的模块、分区、脚本和实测范围。省略参数可列场景。将 `eam` 换为 `tersoff`、`water`、`deepmd`、`deepmd-kk`、`conp2`、`plumed` 或 `all`。硬件用 `cpu/p100/v100`，账户用 `hs/tc`。完整数据见[构建与模板表](lammps-builds.json)。回到集群可从 LAMMPS 菜单的「按势函数和硬件选脚本」复制。

```bash
python3 scripts/lammps_select.py --case eam --hardware p100 --account hs
```

DeePMD 3.2.0 的新算例选 `deepmd-3.2.0-source` 系列。旧 PLUMED 2.9.4 组合依赖已停止提供新入口的离线安装，迁移步骤见 [DeePMD-kit](deepmd-kit.md)。

先看返回结果中的实测版本、显存型号和模型格式，再给出推荐。对没有收录的势，查官网指南或目标构建支持的具体样式。全量构建表中的一个模板只能说明该模块有提交入口。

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
