# MatterSim 的单点与结构弛豫

在同一模型、精度和同批结构上先测单点能量与力，记录 CPU/GPU 型号、吞吐、显存及是否计算应力。用 ASE calculator 时按[共用计时方法](benchmark.md)处理缓存。[MatterSim 单点](https://yuansuan.top/docs/mattersim-single-point/)

比较结构弛豫时固定初始结构、力阈值和优化器，同时报告达到阈值的步数与总墙时。若上游是 [MatterGen](mattergen.md)，生成和筛查分开计时。[MatterSim 结构弛豫](https://yuansuan.top/docs/mattersim-structural-relaxation/) · [生成结构的筛查](https://yuansuan.top/docs/mattergen-mattersim-screening/)
