# yskill · 鸢算科技 HPC 集群使用助手

yskill 是面向鸢算科技 HPC 集群用户的 Codex 技能。用户可以用它选择软件、计算资源和提交脚本，也可以用自己的输入比较并行参数、耗时和核时消耗。

## 在集群上使用

登录鸢算集群的 login01，运行以下命令启动公共 Codex。

```bash
module load codex
codex
```

在 Codex 对话中输入问题，例如：

- `$yskill 我是套餐用户，有 4 张 P100，怎么从 yskit 复制适用的 CP2K 脚本？`
- `$yskill 读取当前目录的 VASP OUTCAR，给我 56 核 CPU 的 KPAR、NCORE 试算方案。`
- `$yskill 我想用同一份 md.tpr 比较 GROMACS 的并行布局，应该改哪里、看哪个结果？`

## 按软件查调优方法

[软件指南索引](SKILL.md)覆盖 27 款软件，可按名称直接打开。例如：

| 我的算例 | 对应指南 |
|---|---|
| VASP 怎么用自己的 k 点测试 KPAR、NCORE 或 NSIM？ | [VASP](references/vasp.md) |
| ABACUS 的 PW、LCAO 在 CPU 和 V100 上怎么选？ | [ABACUS](references/abacus.md) |
| 四张 P100 跑 CP2K，MPI 进程和 OpenMP 线程怎么配？ | [CP2K](references/cp2k.md) |
| 一张 GPU 跑多个 LAMMPS 进程，脚本里的卡数怎么写？ | [LAMMPS](references/lammps.md) |
| 只有 md.tpr，怎么比较 GROMACS 的两种 MPI 布局？ | [GROMACS](references/gromacs.md) |

各软件共用的对照试算、核时比较、吞吐统计与绘图示例在[试算与计时方法](references/benchmark.md)。

## 仓库内容

| 路径 | 作用 |
| --- | --- |
| [SKILL.md](SKILL.md) | 技能入口、适用问题和查询流程 |
| [references](references/) | 集群资源与计费、软件使用、性能调优方法及官网教程索引 |
| [scripts](scripts/) | 查找公共模块与 Slurm 模板、按章节读取官网文档、根据 NKPTS 生成 VASP 并行候选 |
| [agents/openai.yaml](agents/openai.yaml) | Codex 中显示的技能名称和描述 |

模块、提交模板及 Python 环境查询会读取鸢算集群的共享目录。官网文档标题检索和 VASP 候选生成可在装有 Python 3 的电脑上运行。查询在线教程正文需要访问鸢算官网。

[鸢算科技文档中心](https://yuansuan.top/docs/)
