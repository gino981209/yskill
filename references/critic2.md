# Critic2 密度积分与批处理

在 analysis.cri 写明结构、密度和所需积分，检查电荷与盆体积。比较并行布局或多份结构的总吞吐时先固定输入网格。大网格计算通过 Slurm 运行，每份输入使用独立目录。本站 8173M 独立任务样例的 1 与 4 个 worker 吞吐为 3.6114 和 8.3415 份/秒。[网格、盆体积与积分检查](https://yuansuan.top/docs/critic2-grid-convergence/) · [独立输入批处理实测](https://yuansuan.top/docs/compute-bench-batch/)
