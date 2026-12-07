# Phonopy 的位移、收力与后处理

小结构可在登录节点生成位移。每个超胞的 DFT 力计算在独立目录通过 Slurm 提交，收力时按位移 YAML 对应的顺序检查输出，确认 FORCE_SETS 与原子顺序匹配。分别记录生成、力计算和后处理时间。比较后处理布局时固定超胞、力常数及 q 网格。[位移准备与力收集](https://yuansuan.top/docs/phonopy-init-force-collection/)
