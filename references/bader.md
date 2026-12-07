# Bader 电荷分析的网格与批处理

先在单个体系确认结构、电荷密度、参考密度和网格一致，核对 ACF.dat 及电子数闭合。测大网格或多文件时用 Slurm。四份独立输入可采用[批处理对照方法](benchmark.md)，在 8173M 的本站样例中，1 与 4 个 worker 的整批吞吐分别为 0.55419 和 2.0182 份/秒。[参考密度与网格收敛](https://yuansuan.top/docs/bader-charge-grid/) · [独立输入批处理实测](https://yuansuan.top/docs/compute-bench-batch/)
