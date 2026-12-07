# 按软件的并行方式选择试算

先运行 lookup.py software 软件名 和 lookup.py docs 软件名 功能，区分当前可用模块、官方功能和本站测过的组合。按自己所属用户类型用 yskit 取模板并用 cat 核对。下列数字来自本站具体样例或标为候选的试算设计。

## ABACUS、Quantum ESPRESSO 和 GPUMD

| 软件 | 输入与资源布局 | 如何判断 |
|---|---|---|
| ABACUS 3.10.1 | 在独立副本准备 INPUT、STRU、KPT、实际赝势，LCAO 还需数值轨道。分别固定 basis_type、ks_solver、k 网格、初始电荷和精度。8173M 用公共 oneAPI/Intel MPI/MKL 构建，从 28 MPI × 2 线程起，与 56×1 对照。单 P100/V100 用公共 GCC/CUDA 构建，从 1×2 起。如扩到 2/4 卡，核对实际程序对该基组、求解器和卡数的支持及每卡映射 | 在同一基组与求解器内对照 |
| ABACUS 结果判读 | CPU、P100、V100 各在相同物理方法内比较。读取 OUT.*/running_scf.log 的迭代数、最终能量和时间表，另记墙时。本站 Si216、Γ 点，PW 时 CPU 7446 秒、单 V100 981 秒。LCAO 时 CPU 74 秒、单 V100 184 秒。不能把换基组带来的变化报成加速 | 各自比较墙时、迭代与结果 |
| QE 7.6 的 pw.x | 准备 pw.in 与匹配 UPF，各试算单独设 outdir，保持 ecutwfc/ecutrho、占据、k 网格和 conv_thr 不变。CPU 28×2 和单 V100 1×2 是已测起点。CPU 再试 56×1、14×4。多 k 点可在模板的 pw.x 后、-in 前加 -nk 2（等价 -npool 2），进程数要能整除池数且有足够 k 点。Γ 单点用 1 池。ph.x、neb.x 的 image/pool 分配和输入独立核对 | 核对实际 pools、迭代数和 PWSCF 墙时 |
| GPUMD 5.8.1 | run.in、model.xyz、NEP 势文件在算例目录。用 gpumd 模板启动一份 GPU 程序，保留 CPU 辅助线程，改变 Slurm 分配卡数，检查实际设备及各子域大小。固定盒形、模型、平衡状态、积分步数和写盘间隔。每个方向过短时域分解受相互作用截断限制。先单卡，再试 2/4 卡，不为增加卡数改变原算例盒形 | 读取吞吐及温度、能量 |

QE 正常结束看 JOB DONE.、PWSCF 的 WALL 时间和最终能量，同时记录 Slurm 墙时。GPUMD 用同一段生产步的 atom-steps/s 和温度/能量轨迹。本站长晶胞 Si216000 在 V100 16 GB 上四卡约快 2.42 倍，八卡约快 2.61 倍，但八卡同工作量的卡时约为单卡的 3.07 倍。[ABACUS 编译与性能实测](https://yuansuan.top/docs/abacus-compiler-performance/) · [QE 实测](https://yuansuan.top/docs/compute-bench-qe/) · [GPUMD 实测](https://yuansuan.top/docs/compute-bench-gpumd/)

## Gaussian、ORCA、REST

- Gaussian 16 C.01：先在 yskit 选择 Gaussian → 安装到个人目录，在当前目录复制 CPU 模板。作业以 sbatch sub_gaussian_8173m.sh 自己的输入.gjf 提交。当前运行器限定单节点、1 task、56 CPU，每一个 Link1 段都需显式 %NProcShared=56 与 %Mem（以 180G 模板为例可用 160GB，留出开销）。保持 %Chk 所需的结果持久化，临时积分文件用节点本地 scratch，避免在输入里指定 %RWF、%Int 或 %D2E。比同方法、同基组、同几何的 Elapsed time、收敛和 Normal termination。历史 GPU/28 线程数据用于理解方法与规模，不能直接复制到当前公开模板。[Gaussian 实测及个人模板](https://yuansuan.top/docs/compute-bench-gaussian/)
- ORCA 6.1.1：选 8173M CPU 脚本，真实输入名写在 INPUT。使用 orca-run 只启动一次，由 ORCA 调度 MPI 子模块。模板使用整节点 56 核，以 %pal nprocs 56 end 和显式 %maxcore 配套。%maxcore 是每个进程的 MB，例如 2500×56 约 140000 MB，另须给 MPI、积分和系统留空间。看 TOTAL RUN TIME、ORCA TERMINATED NORMALLY、最终能量和峰值内存。比较独立分子批次时记录整批吞吐，避免把 MPI 驱动重复启动。[ORCA 指南](https://yuansuan.top/docs/orca/)
- REST 2026.1.1.6：ctrl.in 的 [ctrl] 中 num_threads 应等于脚本 --cpus-per-task，保持 --ntasks=1。可在不同目录对照 14、28、56 线程，核对线程是否实际生效、最终能量与墙时。按整节点计费，少线程本身不降低每小时单价。[REST 水分子算例](https://yuansuan.top/docs/rest-water-cpu/)

## 势函数与生成模型

- DeePMD-kit 区分 dp train、dp test、Python 推理和 LAMMPS pair_style deepmd。先核对模型格式、元素顺序、后端和模板。推理固定模型、结构/帧、精度与 CPU 线程数，单 CPU 与单 GPU 比 frames/s，固定同张卡测 batch size。训练比较相同训练步数、batch、随机种子和验证误差，记录秒/步及显存，多 GPU 要确认后端已启用分布式训练。标注/训练/探索由 DP-GEN 调不同后端，不能用一次推理推断全流程收益。
- MACE、MatterSim、Calorine 按相同模型和同一批结构测能量/力，保留精度和硬件信息，记录 atoms/s、frames/s、显存与是否算应力。预热、同步 GPU，再计时。使用 ASE calculator 反复读取同一结构会命中缓存，需提供不同真实帧或有控制的坐标变化。已测 MACE Si64 和 Si512 单 V100 相对该基线 CPU 的加速分别为 1.31 和 10.71 倍。MatterSim 先用单点，再用同力阈值和优化器测弛豫步数与总墙时。[势模型推理实测](https://yuansuan.top/docs/compute-bench-inference/) · [MatterSim 单点](https://yuansuan.top/docs/mattersim-single-point/)
- MatterGen 区分生成和随后的 MatterSim 筛查。先用一个小批次的单卡生成模板，固定 checkpoint、生成条件、采样步数、种子、总结构数，记录结构/小时、显存和可解析结构数。不同批大小分别测。单模型多卡扩展需要相应实现。多份独立采样通过不同种子与独立目录分配，可用的核时/套餐模板逐次核实。[MatterGen 批量采样](https://yuansuan.top/docs/mattergen-batch-sampling/) · [MatterSim 筛查](https://yuansuan.top/docs/mattergen-mattersim-screening/)

## 声子、输运与批量分析

Phonopy/ALAMODE/第三阶力常数流程要分开测位移生成、每个位移的力计算、力常数拟合和网格求解。每个 DFT 位移使用独立目录，可用 Slurm 数组，但服从对应分区并发上限。ShengBTE、phono3py、Wannier90、WannierTools 等要同时固定 q/k 网格、频点、散射或迭代条件。先确认模板支持 MPI 或线程，再试候选。把生成新网格的精度研究与同网格的并行加速分别记录。

ASE、Bader、critic2、VASPKIT 等有大量独立结构时，可在一台已分配 CPU 节点上各用独立目录先后比较 1 和 4 个单进程 worker，用同一批输入的“完成份数/秒”及整批墙时。约束每个子进程的 BLAS/OMP 线程，避免 4 个进程各开 56 线程。判断实测是提高单体系速度还是提高独立体系总吞吐。本站四份 ASE 铜晶胞的批吞吐约提升 3.53 倍，其他工具还取决于读盘和启动开销。[独立输入批处理实测](https://yuansuan.top/docs/compute-bench-batch/)
