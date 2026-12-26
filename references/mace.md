# MACE 的力预测吞吐

固定模型、精度和结构，对比 CPU 与单 GPU 的能量、力和每秒处理的原子数。用 ASE calculator 时按[共用计时方法](benchmark.md)处理预热、GPU 同步与结构缓存。

本站已测 Si64 和 Si512，单 V100 相对该 CPU 基线分别加速 1.31 倍和 10.71 倍。用自己的结构规模重测，再决定是否占用 GPU。[MACE 不同体系规模实测](https://yuansuan.top/docs/compute-bench-inference/)

## 在 MACE 0.3.16 中选择 DFT-D3

先确认训练标签和现有计算器是否已包含色散贡献，避免重复叠加。默认不开启 D3。加载 `module load mace/0.3.16` 后，按计算方式选一个接口。

| 需求 | 可用方式 |
|---|---|
| 给 `mace_mp` 增加 D3 | 内置 `torch-dftd 0.5.3`，可用 CPU、P100 或 V100 |
| 用 Python 或 ASE 单独算 D3 | `dftd3 1.7.0`，导入 `from dftd3.ase import DFTD3`，使用 CPU |
| ASE 调用经典命令行 | `dftd3 3.2.1`，导入 `from ase.calculators.dftd3 import DFTD3`，使用 CPU，单独目录运行 |

若参考设定确实要求 PBE 和 BJ 阻尼，在原来的 `mace_mp(...)` 参数中加入 `dispersion=True, damping="bj", dispersion_xc="pbe"`。保留原模型路径、设备与精度。计算经 Slurm 提交，先在同一构型比较开启前后的能量、力和应力。其他泛函要核实 D3 参数。
