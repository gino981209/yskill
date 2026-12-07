# ASE 的独立结构批处理

用四份独立结构在一台已分配的 CPU 节点上，对照串行与四个单进程 worker，各自在独立目录运行，限制 BLAS/OMP 线程。本站四份 ASE 铜晶胞在 8173M 上的吞吐从 0.12642 增至 0.44585 份/秒，约 3.53 倍。若使用 calculator，另看[共用计时方法](benchmark.md)中的缓存与预热说明。[ASE 四份输入的命令与计时](https://yuansuan.top/docs/compute-bench-batch/)
