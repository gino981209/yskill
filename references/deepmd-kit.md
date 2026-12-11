# DeePMD-kit 的训练、推理与 LAMMPS 接口

区分 dp train、dp test、Python 推理和 LAMMPS pair_style deepmd。先核对模型格式、元素顺序、后端和模板。

集群已确定退役并最终删除离线安装包部署的 `deepmd-kit/3.2.0-offline`（`/public/software/deepmd-kit/3.2.0-cuda12.9`），删除日期待定。新建 3.2.0 训练、测试和推理作业使用源码版 `module load deepmd-kit/3.2.0`。

新建 LAMMPS 作业选模块名含 `deepmd-3.2.0-source` 的对应卡型构建。迁移旧脚本时，检查 `module load`、`source .../env.sh` 和显式库路径；旧的 `deepmd-3.2.0-plumed-2.9.4` 构建依赖离线库。先在源码版用原模型和少量构型核对能量、力与元素顺序，再切换后续生产作业。

推理固定模型、结构/帧、精度与 CPU 线程数，单 CPU 与单 GPU 比 frames/s，固定同张卡测 batch size。

训练比较相同训练步数、batch、随机种子和验证误差，记录秒/步及显存，多 GPU 要确认后端已启用分布式训练。在 [DP-GEN](dpgen.md) 中按阶段计时，LAMMPS 的域分解和 GPU 设置见 [LAMMPS](lammps.md)。[同模型批量推理实测](https://yuansuan.top/docs/compute-bench-inference/)
