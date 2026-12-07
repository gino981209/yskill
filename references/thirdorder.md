# thirdorder 的位移与三阶力常数

将 sow 生成位移、各位移 DFT 求力和 reap 重建三阶力常数分别计时。各组使用相同超胞和截断，力计算可用 Slurm 数组。reap 的原子编号和位移文件顺序要与 sow 保持一致，先核对缺失输出，再将结果交给 [ShengBTE](shengbte.md)。[按位移顺序收集原子力](https://yuansuan.top/docs/thirdorder-reap/)
