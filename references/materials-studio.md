# Materials Studio 2024 单节点 CPU 作业

在 Windows 的 Materials Studio 导出所选模块的计算输入和配套文件，上传到独立工作目录。只有项目文件或结构截图时，先确认要用的计算模块和任务类型。集群提供 Linux 计算后端，使用 Slurm 提交，无需在客户端连接 Gateway。

## 复制适合输入的模板

在 login01 进入输入目录，运行 `yskit`，选择「第一性原理计算 → Materials Studio → 2024 → 复制 Slurm 脚本」，按用户类型选模块。两类用户都使用 `cpu-8173m`，从核时余额按整节点每小时 56 核时扣费。模板自动加载环境。旧副本不会自动更新，先在新目录复制再比较，保留用户已改过的文件。

以 DMol³ 为例，目录里有 `sample.input` 和 `sample.car`。在复制后执行以下命令。

```bash
cat sub_ms2024_dmol3.sh
sbatch sub_ms2024_dmol3.sh
squeue -u "$USER"
```

有多组输入时将第二行换成 `sbatch sub_ms2024_dmol3.sh sample`，只提交一次。同一目录内不同计算可能共用日志文件，勿并发写入。检查脚本中的 `--nodes=1`、`--ntasks` 和 `--cpus-per-task`，用 `vim` 修改或在脚本名前覆盖参数，如 `sbatch --ntasks=4 sub_ms2024_dmol3.sh sample`。公共启动器会传递并行参数，直接用 `sbatch` 即可，额外的 `mpirun` 会重复启动任务。

## 先看程序输出，再判断用了多少核

下列专用模板默认申请 56 个任务、每任务 1 线程。表中实测为 2026-12-12 在 8173M 上的功能验证，实际进程数与运行速度分别判断。

| 模块和模板 | 需要的输入 | 运行后看什么 |
|---|---|---|
| CASTEP · `sub_ms2024_castep.sh` | 同名前缀的 `.cell` 和 `.param` | 查看 `.castep` 的并行信息、收敛状态与 `Total time`。本次沿用原模板 |
| DMol³ · `sub_ms2024_dmol3.sh` | 同名前缀的 `.input` 和 `.car` | `.outmol` 的 `parallel run with` 和 `DMol3 job finished successfully`。氢体系 56 原子用了 56 个进程，2 原子自动降至 2 个 |
| GULP · `sub_ms2024_gulp.sh` | `.gin` 及其引用文件 | `.gout` 中看 `Number of CPUs` 和 `Job Finished at`。MgO 单点用了 56 核 |
| DFTB+ · `sub_ms2024_dftb.sh` | `.hsd`、结构及 Slater–Koster 参数 | `.dftb` 中看 `MPI processes` 和 `DFTB+ run finished`，小体系见下节 |
| Forcite · `sub_ms2024_forcite.sh` | 调用 Forcite 的 MaterialsScript `.pl` 和关联输入 | 甲烷优化启动了 56 个 MPI 进程。检查 `MatStudioLog.htm` 结尾状态及优化输出，脚本里的串行步骤仍是串行 |
| ONETEP · `sub_ms2024_onetep.sh` | `.dat` 及引用的赝势等文件 | LiF 单点实际用 51 个进程。查看 `.onetep` 末尾的 `TOTAL TIME` 和 `Job completed:`。若缺失，查看 `.error_message`，启动器会检查新输出 |
| QMERA · `sub_ms2024_qmera.sh` | `.csin` 和关联的片段文件 | Stone-Wales 能量算例的 DMol³ 部分使用 56 个进程。核对 `.csout` 的 `ChemShell exiting code 0` 和量子后端日志 |

作业系统显示 `COMPLETED` 时仍要查看本次生成的结果和收敛信息。查找启动过程中的容器错误，参考 [Apptainer 环境检查](software.md#apptainer-环境检查)。

## DFTB+ 进程网格过大

遇到 `Insufficient atoms` 或 `Processor grid ... too big`，先检查算例大小和实际进程网格。执行 `cat sub_ms2024_dftb.sh`，确认 `export MS_DFTB_AUTO=1`。当 `--ntasks=56` 时，当前模板按可识别的 GenFormat 或 XYZFormat 结构头选择启动规模。

| 原子数 | 默认启动的 MPI 进程 |
|---|---:|
| 少于 64 | 1 |
| 64–127 | 4 |
| 128–255 | 16 |
| 256 及以上 | 56 |

不能判断原子数，或检测到 BlockSize、Groups、ProcessorGroups 自定义设置时，自动模式保守地用 1 个进程。上述选择只改变实际启动规模，Slurm 仍分配整节点。2、128、256 原子氢体系分别以 1、16、56 个进程跑通。其他基组、网格或分组需单独试算。

需要固定进程数时，用 `vim sub_ms2024_dftb.sh`，按 `i`，将 `MS_DFTB_AUTO=1` 改成 `MS_DFTB_AUTO=0`，再把 `#SBATCH --ntasks=56` 改为已验证的进程数。按 Esc，输入 `:wq` 回车保存。新目录重算并核对 `.dftb`。

## 其他入口

- MesoDyn 先核对参数文件的 `processors` 三维网格。若为 `2 2 2`，可用 `sbatch --ntasks=8 sub_ms2024_mesodyn.sh`。需要控制文件时，在脚本后依次写参数文件名和控制文件名。
- Cantera 与通用 MaterialsScript 默认单进程。先检查用户脚本如何分工，使用 Forcite 时优先选其专用模板。
- AmorphousCell、DFTBpara、Kinetix、VAMP 的当前集群启动器只接受单进程。DFTBpara 与 DFTB+ 是不同入口。
- 以上几项沿用原配置，本轮未逐项实算。完整模板说明可用 `cat /public/software/materials-studio/2024/README.md` 查看。

## CASTEP 的临时文件与续算

常规 CASTEP 模板将容器的 /tmp 绑定到节点本地的作业专属目录。`.castep`、`.check` 等计算生成的结果保存在提交目录。

启动前和运行中检查临时盘，运行期间每 2 秒检查一次。可用空间降至 30 GiB 时警告一次，剩余不超过 20 GiB 时拒绝启动或停止本次计算。作业正常结束、报错或取消均尝试清理自己的临时目录。强制中断遗留的新版目录由 CPU 节点定时复查，首次确认空闲满 30 分钟后才可能回收。请勿将需要续算的文件放到临时目录。

如果出现本地盘空间不足，请向技术支持提供作业号和节点名。不要清空 /tmp。预留线是定期检查的停止条件，无法限制一次性大写入。

## 本地和共享临时盘

常规脚本默认使用计算节点本地盘。确认本地空间不够时，在各自独立的作业目录运行 `yskit`，选择「第一性原理计算 → Materials Studio → 2024 → 复制 Slurm 脚本 → 用户类型」，选择对应模块的「共享临时盘」。其他模块保留常规入口。已复制的旧脚本不会自动变更。

| 模块 | 共享临时盘脚本 |
|---|---|
| CASTEP | sub_ms2024_castep_shared.sh |
| DMol³ | sub_ms2024_dmol3_shared.sh |
| ONETEP | sub_ms2024_onetep_shared.sh |
| QMERA | sub_ms2024_qmera_shared.sh |

以一个只含一套 CASTEP 输入的目录为例：

```bash
cat sub_ms2024_castep_shared.sh
vim sub_ms2024_castep_shared.sh
sbatch sub_ms2024_castep_shared.sh
squeue -u "$USER"
```

保留脚本中的 `#SBATCH --licenses=public_scratch@data:1` 和共享模式设置。四个模块与 [Gaussian](gaussian.md) 合计只有一个共享临时盘名额，排队原因 Licenses 表示等待名额。不要手动把临时目录指向 /public，不要在已有作业运行中切换。共享盘保护线取容量的 5% 和 20 GiB 中的较大值。

临时盘会被回收。检查点和结果保留在提交目录，ONETEP 的 .dkn 也要留在工作目录。CASTEP、DMol³、QMERA 遇到同名 tmp 目录、文件或链接时，请另建干净目录并复制所需输入，勿直接删除旧数据。
