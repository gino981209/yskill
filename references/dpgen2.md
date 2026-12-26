# DPGEN2 0.1.0 主动学习

在 login01 的项目目录运行 `yskit`。选择「机器学习势 → DPGEN2 → 0.1.0 → 生成主动学习工作流」。选择账户类型、训练后端、训练和探索资源，按目标选择 FP 标注方式。

| 目标 | 向导选项 | 需提供和检查的内容 |
|---|---|---|
| 使用第一性原理参考数据 | VASP 第一性原理标注 | 选择 VASP 版本。检查 INCAR、kspacing 和 `fp.inputs_config.pp_files` 中每种元素的赝势路径 |
| 蒸馏已有势模型 | DeePMD 教师模型标注 | 输入可信的非自旋冻结能量模型 `.pth` 或 `.pb`，例如 `models/teacher.pth`。不需要 INCAR、赝势或 VASP 命令 |

教师路径相对于启动 yskit 的目录解析，也可填绝对路径。向导在 `input.json` 中写入 `fp.type=deepmd`、`fp.run_config.teacher_model_path` 和专用 `fp-python` 推理入口。模型不会被复制，运行期间保持文件不变。核实模型覆盖所需元素、构型和物理条件，勿填训练检查点。新标签继承教师模型的误差，需要独立验证时另取第一性原理参考。

## 生成后先检查

训练和标注可选 CPU、P100 或 V100，探索用相应 GPU 版 LAMMPS。CPU 整节点扣核时。GPU 按用户类型选 hs 或 tc，每个 GPU 任务默认一张卡。多个模型会分别排队，初次试跑建议每步并发 1。预览三个阶段的资源和标注方式，再生成新目录。这一步只创建文件。

```bash
module load dpgen2/0.1.0
dpgen2 -v
cd dpgen2-work
cat README.md
cat input.json
cat train.json
```

若目录名称不同，按实际生成路径进入。按说明放好 `init` 的 deepmd/npy 初始标注数据及 POSCAR。核对 `type_map.raw`、元素顺序、质量、数据清单及各体系的原子类型。只在 VASP 模式下检查 INCAR 和赝势。核对训练步数、探索温度与步数、偏差阈值、最大迭代和每轮标注数。PyTorch 训练保留 `run-dp.sh` 的 `--pt`。配置包含绝对路径，换工作目录时重新生成并检查。

```bash
bash check.sh
```

检查通过仅说明准备环节通过。确认准备开始计算后，在 login01 的 screen 会话内执行 `bash run.sh`。保留 LocalContext 与 Slurm 配置，各计算步骤经 DPDispatcher 提交。勿在登录节点直接运行训练或推理。

## 检查回流和收敛

- 在工作流目录用 `dpgen2 status input.json 工作流ID` 查看阶段进度，用 `squeue -u "$USER"` 和 `sacct -j 作业号` 查调度状态。
- 训练看 `lcurve.out`，探索看 `model_devi.out`。VASP 标注看 OUTCAR，教师标注看 `fp.log`、能量、力与维里数据。检查 `iter-XXXXXX--collect-data/workdir/` 下新增数据是否回流。
- 逐阶段检查 `cvged`。达到迭代上限而显示 `converged NO` 仍未收敛。流程显示 Succeeded 也需验证模型精度。
- 关闭主控不会自动取消已提交作业。重启前确认原主控和计算作业状态，保留原工作流与依赖数据，先看失败步骤的 `log.txt`。
