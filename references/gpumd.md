# GPUMD 的盒形、GPU 数与吞吐

run.in、model.xyz、NEP 势文件在算例目录。用 gpumd 模板启动一份 GPU 程序，保留 CPU 辅助线程，改变 Slurm 分配卡数，检查实际设备及各子域大小。固定盒形、模型、平衡状态、积分步数和写盘间隔。每个方向过短时域分解受相互作用截断限制。先单卡，再试 2/4 卡，不为增加卡数改变原算例盒形。

用同一段生产步的 atom-steps/s 和温度、能量轨迹做对照。本站长晶胞 Si216000 在 V100 16 GB 上四卡约快 2.42 倍，八卡约快 2.61 倍，但八卡同工作量的卡时约为单卡的 3.07 倍。[GPUMD 实测](https://yuansuan.top/docs/compute-bench-gpumd/)
