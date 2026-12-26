# yskill · 鸢算科技 HPC 集群使用助手

yskill 是面向鸢算科技 HPC 集群用户的 Codex 技能。用户可以用它选择软件、计算资源和提交脚本，也可以用自己的输入比较并行参数、耗时和核时消耗。

## 下载和离线使用

[下载最新版 yskill.zip](https://github.com/gino981209/yskill/releases/latest/download/yskill.zip) · [发行说明与 SHA-256](https://github.com/gino981209/yskill/releases/latest) · [官网使用说明](https://yuansuan.top/docs/yskit-guide/#yskill)

解压后，将含有 `SKILL.md` 的整个 `yskill` 文件夹放入支持该格式的 AI 助手的技能目录，新开会话即可使用。也可以直接打开 Markdown 文件阅读。

- [新用户快速上手](references/handbook/index.md)包含 8 篇完整文档及其配图，覆盖登录传文件、门户、计费、module、yskit、Slurm、Linux 常用命令和 AI Agent 辅助科研。
- [常见问题](references/common-questions.md)可按现象找到第一条检查命令，例如作业一直排队、核时提交被拒、Gaussian 换输入文件。
- 在解压的技能目录运行 `python3 scripts/lookup.py --version` 查看发行版本。运行 `python3 scripts/guide.py login --offline --headings` 可列出文件传输指南的章节。

## 在集群上使用

登录鸢算集群的 login01，运行以下命令启动公共 Codex。

```bash
module load codex
codex
```

在 Codex 对话中可以这样提问。

- `$yskill 我是套餐用户，有 4 张 P100，怎么从 yskit 复制适用的 CP2K 脚本？`
- `$yskill 读取当前目录的 VASP OUTCAR，给我 56 核 CPU 的 KPAR、NCORE 试算方案。`
- `$yskill 我想用同一份 md.tpr 比较 GROMACS 的并行布局，应该改哪里、看哪个结果？`

## 查询作业限制和内存

在解压后的 yskill 目录可离线运行下列命令。卡数按每节点填写，输出为主机内存。

~~~bash
python3 scripts/lookup.py limits
python3 scripts/lookup.py memory cpu-8173m
python3 scripts/lookup.py memory gpu-8p100-hs 2
python3 scripts/lookup.py memory gpu-8v100-16g-hs 4
~~~

在集群上可以运行 `python3 /etc/codex/skills/yskill/scripts/lookup.py software fluent --user-type hs` 列出 Fluent 核时模板，或进入 `yskit` 的「工程仿真（CAE）」选择产品和资源。

## 按软件查调优方法

[软件指南索引](SKILL.md)收录 34 篇软件指南，可按名称直接打开。

| 我的算例 | 对应指南 |
|---|---|
| Fluent、MAPDL 和 CFX 哪些资源做过实际求解？ | [ANSYS 2025 R2](references/ansys.md) |
| 怎样确认 MPH 模型实际调用了 GPU？ | [COMSOL 6.4](references/comsol.md) |
| 账户有余额却一直排队，如何查并发与内存？ | [分区规则和排查](references/cluster.md) |
| CP2K 和 ABACUS 怎么按计算方法、用户类型和硬件选择脚本？ | [CP2K](references/cp2k.md#按方法选脚本) · [ABACUS](references/abacus.md#按方法选脚本) |
| Gaussian、CASTEP 等临时文件超出本地磁盘时怎么办？ | [共享临时盘](references/materials-studio.md#本地和共享临时盘) |
| 168 原子的 CP-VASP 单卡算例快了多少？ | [CPU、P100 和 V100 对照](references/vasp.md) |
| 做 NEB 时，哪些步骤可以在登录节点完成，哪些要提交 Slurm？ | [ATST-Tools](references/atst-tools.md) |
| 怎样用 AbacusCopilot 将 CIF 转成 STRU？ | [ABACUS 与 AbacusCopilot](references/abacus.md) |
| 怎样选择 VASP 或 DeePMD 教师模型标注？ | [DPGEN2](references/dpgen2.md) |
| USPEX 26.5 和 10.6 的启动命令有什么区别？ | [USPEX](references/uspex.md) |
| QE 的 pw.x、ph.x 和 neb.x 在 8173M 上怎样分配进程和线程？ | [Quantum ESPRESSO](references/qe.md) |
| 为什么 DFTB+ 申请 56 核却只启动了 1 个进程？ | [Materials Studio](references/materials-studio.md) |
| 如何区分串行入口、多线程和 MPI 脚本？ | [CPU 模板与实际并行度](references/benchmark.md#cpu-模板与实际并行度) |
| VASP 怎么用自己的 k 点测试 KPAR、NCORE 或 NSIM？ | [VASP](references/vasp.md) |
| ABACUS 的 PW、LCAO 在 CPU 和 V100 上怎么选？ | [ABACUS](references/abacus.md) |
| 四张 P100 跑 CP2K，MPI 进程和 OpenMP 线程怎么配？ | [CP2K](references/cp2k.md) |
| 一张 GPU 跑多个 LAMMPS 进程，脚本里的卡数怎么写？ | [LAMMPS](references/lammps.md) |
| 只有 md.tpr，怎么比较 GROMACS 的两种 MPI 布局？ | [GROMACS](references/gromacs.md) |
| 怎么用 RASPA3 提交甲烷吸附算例并读取平均吸附量？ | [RASPA3](references/raspa3.md) |

各软件共用的对照试算、核时比较、吞吐统计与绘图示例在[试算与计时方法](references/benchmark.md)。

## 仓库内容

| 路径 | 作用 |
| --- | --- |
| [SKILL.md](SKILL.md) | 技能入口、适用问题和查询流程 |
| [references](references/) | 集群资源与计费、软件使用、性能调优方法及官网教程索引 |
| [scripts](scripts/) | 查找公共模块与 Slurm 模板、按章节读取官网文档、根据 NKPTS 生成 VASP 并行候选 |
| [agents/openai.yaml](agents/openai.yaml) | Codex 中显示的技能名称和描述 |

模块、提交模板及 Python 环境查询会读取鸢算集群的共享目录。官网文档标题检索和 VASP 候选生成可在装有 Python 3 的电脑上运行。新手专题的正文和配图可离线阅读。其余教程的完整正文从鸢算官网按需读取。

[鸢算科技文档中心](https://yuansuan.top/docs/)
