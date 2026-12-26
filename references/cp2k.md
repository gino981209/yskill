# CP2K 并行试算

**CPU**　2026.2 的 8173M 模板是 28×2，模块 cp2k/2026.2-8173m。cp2k.psmp 读 input.inp，写 cp2k.out。固定 56 核先试 56×1、28×2、14×4，在各副本修改 --ntasks 和 --cpus-per-task，保留 OMP_NUM_THREADS 跟随 Slurm 及原 MPI 的绑核设置。坐标、基组、势、网格、SCF、起始波函数和输出频率保持相同。MPI 进程多时分别检查每 rank 的数据复制开销与内存。

**GPU**　2026.2 核时模板默认单卡 1×2。同一张卡先比 1×2 与 1×4，CPU 配额允许时再加 1×8，再在 2 或 4 卡上从每卡 1 MPI 开始。四卡 4×4 需要 4 张卡和 16 个 CPU 核。同步修改 --gres、--ntasks、--cpus-per-task，保留模板的 MPI 绑核和线程设置。读取分区实际 CPU/卡约束。同卡多 MPI 会共享显存，先确认基线。同一 Quickstep 方法下区分普通 DFT 与混合泛函、传统 HFX 与 RI-HFX，对照程序实际启用的 DBCSR、GRID 等后端和各步骤时间。[CP2K GPU 参数](https://yuansuan.top/docs/cp2k-gpu-parameters/)

~~~bash
cat sub_cp2k_2026.2_8173m.sh
vim sub_cp2k_2026.2_8173m.sh
sbatch sub_cp2k_2026.2_8173m.sh
~~~

以套餐用户的四张 P100 为例，先运行 `yskit`，选择「查询本人账户状态」，确认本人有效套餐尚可用 4 卡，复制 tc_user 下 CP2K 2026.2 的 P100 脚本 sub_cp2k_2026.2_p100.sh。保留 --partition=gpu-8p100-tc、cp2k/2026.2-p100、线程变量和原 mpirun 绑核行，修改 --gres=gpu:p100-16g:4、--ntasks=4。同一算例先设 --cpus-per-task=2，再在独立目录试 4（共 16 CPU），分别 sbatch 提交。可串行完成两组以适配四卡套餐上限。历史 96 原子 PBE 在四张 P100、4×2 的时间为 52.872 秒，4×4 的收益需要用实际输入测。公开验收记录在 /public/slurm_scripts/tc_user/cp2k/2026.2/VALIDATION.md。

完成后读 cp2k.out 的 SCF 迭代、ENERGY、TIMING 表中 CP2K 总时间及 PROGRAM ENDED AT。核对 Slurm 退出码和内存。本站 water64 算例 8173M 为 84.755 秒，V100 16 GB 单卡为 211.28 秒。客户的基组、网格、求解器会改变瓶颈，先用真实输入测试。[CP2K CPU/GPU 实测](https://yuansuan.top/docs/compute-bench-cp2k/)

## 按方法选脚本

在输入目录运行 `yskit`，选择「第一性原理计算 → CP2K → 按计算方法和硬件选脚本」。选计算方法、用户类型、硬件和版本，核对模块、分区、卡数与 MPI × 线程。选「复制到当前目录」，再用 cat 阅读、vim 修改。此入口仅复制脚本，不会更改输入参数或提交作业。

AI 助手在技能目录可离线查模板清单。例如：

```bash
python3 scripts/dft_select.py cp2k pbe hs cpu
python3 scripts/dft_select.py cp2k pbe tc v100
```

pbe 对应常规 DFT，hfx 供杂化泛函对照，ri-hfx 供带辅助基组的计算。已有输入沿用原方法和版本。 hs 和 tc 分别对应核时与套餐，硬件可选 cpu、p100、v100。可加 `--version` 选择清单内的版本。脚本来自发布时的快照，提交前核对 login01 当前模板。

## 单卡 V100 16 GB 的线程对照

CP2K 2026.2，单点起算，每组两次。下表为程序 TIMING 中的 CP2K 平均秒数。CPU 对照用 8173M 的 28 MPI × 2 线程。GPU 每组 1 MPI，固定配额内限制可用核心并优先绑定显卡所在插槽的物理核。

| 水盒 | 单卡 2 线程 | 单卡 8 线程 | 纯 CPU |
|---|---|---|---|
| 96 原子 | 75.68 | 56.08 | 33.06 |
| 192 原子 | 211.46 | 149.79 | 82.15 |

这两组单卡测试中，8 线程比 2 线程分别省时约 25.9% 和 29.2%，两组纯 CPU 都更快。用自己的输入复核。复制脚本后在独立目录对照 `--cpus-per-task=2`、`4`、`8`，保持单卡、单进程，检查 `OMP_NUM_THREADS` 与申请一致。记录 SCF 步数、能量、程序总时间和作业耗时。不要把这个结果直接套到其他卡型或计算方法。
