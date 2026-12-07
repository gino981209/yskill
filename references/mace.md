# MACE 的力预测吞吐

固定模型、精度和结构，对比 CPU 与单 GPU 的能量、力和每秒处理的原子数。用 ASE calculator 时按[共用计时方法](benchmark.md)处理预热、GPU 同步与结构缓存。

本站已测 Si64 和 Si512，单 V100 相对该 CPU 基线分别加速 1.31 倍和 10.71 倍。用自己的结构规模重测，再决定是否占用 GPU。[MACE 不同体系规模实测](https://yuansuan.top/docs/compute-bench-inference/)
