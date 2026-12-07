# MatterGen 的生成吞吐与筛查

将生成与随后的 [MatterSim](mattersim.md) 筛查分开计时。先用一个小批次的单卡生成模板，固定 checkpoint、生成条件、采样步数、种子、总结构数，记录结构/小时、显存和可解析结构数。不同批大小分别测。

单模型多卡扩展需要相应实现。多份独立采样通过不同种子与独立目录分配，可用的核时/套餐模板逐次核实。[MatterGen 批量采样](https://yuansuan.top/docs/mattergen-batch-sampling/) · [MatterSim 筛查](https://yuansuan.top/docs/mattergen-mattersim-screening/)
