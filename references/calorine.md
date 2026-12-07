# Calorine 批量预测的帧数与设备选择

用相同 NEP 模型、精度和真实帧分别测 CPU 与 GPU 的能量、力，按整批帧数/秒比较。记录显存与应力开关。经 ASE calculator 逐帧调用时留意缓存，参见[共用计时方法](benchmark.md)。

本站 8173M 与 V100 16 GB 对照中，8 帧时 CPU 为 17.039 帧/秒、GPU 为 12.474 帧/秒。到 64 帧，CPU 为 17.531、GPU 为 88.311 帧/秒。先确定用户的实际批量。[Calorine GPU 批量预测](https://yuansuan.top/docs/calorine-gpu-batch/) · [不同帧数实测](https://yuansuan.top/docs/compute-bench-inference/)
