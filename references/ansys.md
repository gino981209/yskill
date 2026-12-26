# ANSYS 2025 R2 工程仿真

在 login01 进入本次算例的独立目录，运行 `yskit ansys`。也可在 `yskit` 首页的「工程仿真（CAE）」下选 ANSYS → 2025R2 → 按产品、节点和计算资源选脚本。选求解器、用户类型和资源，复制脚本。用 `yskit ansys --results` 查实测范围。模块名为 `ansys/2025R2`。

只想列出核时用户可用的 Fluent 模板时，在 login01 运行 `python3 /etc/codex/skills/yskill/scripts/lookup.py software fluent --user-type hs`。将 `fluent` 换成 `mapdl` 或 `cfx` 可切换产品，`--match v100` 可进一步筛选显卡。

## 按已有输入选模板

| 任务 | 主输入 | 选择与已验证范围 |
|---|---|---|
| Fluent | 批处理 `run.jou` 及被引用的网格、case、data | 二维选 2D 模板。三维方腔完成单节点 56 进程、双节点 112 进程和 V100 16 GB 原生单卡求解 |
| Mechanical APDL | `model.inp` | 静力 PCG 已测单节点及双节点 DMP、V100 16 GB 单卡兼容模式 |
| CFX | `model.def` | StaticMixer 已测双节点 112 进程，核对残差与质量、能量平衡 |
| LS-DYNA | `model.k` | CPU 单节点 56 线程 SMP。核对时间步、能量比和终止原因 |
| Rocky DEM | `model.rocky` 与工程依赖 | CPU 单节点或 V100 16 GB 单卡，核对时间状态和保存的项目 |
| Lumerical FDTD | `model.fsp` | 2D 示例完成 CPU 引擎仿真与写回。提交前备份工程 |

Workbench 和 CFX-Pre 验证过工程读写或前处理。CFD-Post 需另核对提取值。Electronics Desktop、Polyflow、ICEM CFD、MODE、TurboGrid、System Coupling、Aqwa 的模板仍需用实际工程验证。不要将已有模板、能启动或能读工程作为求解完成的依据。先确认所需产品、并行规模和加速功能的许可。

## Fluent 三维单卡示例

假设使用 V100 16 GB 核时分区，已复制对应单卡脚本。先确认模型支持原生 GPU 求解器，日志命令文件能在无图形界面下读入、迭代、写结果和退出。

```bash
pwd
cat sub_ansys_fluent_v100_1.sh
cat run.jou
sbatch sub_ansys_fluent_v100_1.sh run.jou
```

脚本按所选规模检查进程、线程与可见设备。切换卡数或双节点时重新选对应模板，保留配套启动参数。双节点 CFX 示例用 `sbatch sub_ansys_cfx_multi.sh model.def`。核时 GPU 选 hs，套餐 GPU 选已购型号的 tc，CPU 走核时。见[资源及主机内存](cluster.md)。

在 `ax-fluent-作业号.out` 和对应 `.err` 中核对版本、输入、设备、进程、许可证和报错。查看求解日志的残差、监控量和输出文件是否更新。P100、V100 32 GB 和多卡 GPU 模板尚缺完整求解验证，不能外推单卡结论。
