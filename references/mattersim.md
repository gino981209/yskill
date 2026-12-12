# MatterSim 的单点与结构弛豫

在同一模型、精度和同批结构上先测单点能量与力，记录 CPU/GPU 型号、吞吐、显存及是否计算应力。用 ASE calculator 时按[共用计时方法](benchmark.md)处理缓存。[MatterSim 单点](https://yuansuan.top/docs/mattersim-single-point/)

比较结构弛豫时固定初始结构、力阈值和优化器，同时报告达到阈值的步数与总墙时。若上游是 [MatterGen](mattergen.md)，生成和筛查分开计时。[MatterSim 结构弛豫](https://yuansuan.top/docs/mattersim-structural-relaxation/) · [生成结构的筛查](https://yuansuan.top/docs/mattergen-mattersim-screening/)

## CPU 线程对照

`mattersim/1.2.5` 的 CPU 模板默认 1 个进程、4 个线程。用 `cat sub_mattersim_1.2.5_8173m.sh` 核对 `--cpus-per-task` 和 OMP、MKL、OpenBLAS 设置。试算线程数时保留一个进程，使用独立目录，保持模型、输入和优化步数相同。

2026-12-12 在同一台 8173M 上对 128 原子硅做最多 3 步弛豫。按 4、56、56、4 线程的顺序，含启动和加载的墙时依次为 82.26、30.77、30.75、18.25 秒。两次 4 线程差异很大。此例没有证明 56 线程稳定更快。先预热，再交替重复，另计稳定的单步时间。保留 4 线程作起点。
