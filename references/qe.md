# Quantum ESPRESSO（QE）的 MPI、线程与 k 点池

准备 pw.in 与匹配 UPF，各试算单独设 outdir，保持 ecutwfc/ecutrho、占据、k 网格和 conv_thr 不变。CPU 28×2 和单 V100 1×2 是已测起点。CPU 再试 56×1、14×4。多 k 点可在模板的 pw.x 后、-in 前加 -nk 2（等价 -npool 2），MPI 进程总数应能被池数整除且有足够 k 点。Γ 单点用 1 池。ph.x、neb.x 的 image/pool 分配和输入独立核对。

核对输出中的实际 pools 与迭代数。正常结束看 JOB DONE.、PWSCF 的 WALL 时间和最终能量，同时记录 Slurm 墙时。[QE 实测](https://yuansuan.top/docs/compute-bench-qe/)
