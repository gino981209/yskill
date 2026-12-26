# 软件、环境与功能入口

`module av`（或 `module avail`）列出可发现环境，`module spider 软件名` 查版本，`module show 完整模块名` 看实际设置，`module load 完整模块名` 加载，`module list` 核对。换构建时启用新的 shell 或卸载冲突模块。Slurm 脚本内部也要加载配套环境。MPI、数学库、CUDA 和 Python 环境跟随该版本模板。自选全局 mpirun 或给任意软件叠加最新版 CUDA 可能破坏 ABI。

典型的登录节点操作（在自己的小算例目录）：

```bash
module load vaspkit/1.5.1
module list
command -v vaspkit
vaspkit
```

按交互提示选用户需要的结构、k 路径或结果分析功能。先说明该功能要读取哪些文件以及会写出什么。查询某个具体功能用本 skill 的 `lookup.py docs VASPKIT 关键词`，打开相应教程。只想在新终端直接用 VASPKIT，用户可在 yskit 的 VASPKIT 菜单选择固定到本人 bashrc。qvasp 当前默认 2.26，可显式 `module load qvasp/3.01` 后核对 `module list`。使用 Phonopy 生成位移是预处理，每个超胞的 VASP 力计算仍应通过 sbatch 提交。长轨迹、超大网格、循环处理几千个文件或多核后处理也走作业系统。

## 按工作内容查软件

表中的名字可交给 `lookup.py software 名称` 查具体模块和现有模板。查询列出的是安装入口。是否用 GPU 还取决于具体模块、求解器、算例和本人分区权限。用 `lookup.py docs 软件 功能` 找包含完整输入、操作、输出与图的应用教程。

| 软件 | 用于什么 | 在哪里执行 |
|---|---|---|
| [ANSYS](ansys.md) | Fluent、MAPDL、CFX、Rocky 等 | `yskit ansys` 选择产品与资源，`yskit ansys --results` 查实测 |
| [COMSOL](comsol.md) | MPH 批处理、多物理场求解 | `yskit comsol` 复制 CPU 或单卡脚本，GPU 需模型启用 cuDSS |
| [ATST-Tools](atst-tools.md) | NEB、过渡态搜索及振动分析 | 登录节点准备和分析，选择 ABACUS 或 DeePMD 模板提交 Slurm |
| [AbacusCopilot](abacus.md) | ABACUS 的结构转换、SCF 输入、收敛测试与结果绘图 | 登录节点执行 module load abacuscopilot 后运行 abacp，计算用 yskit 的 ABACUS 模板 |
| [RASPA3、raspalib](raspa3.md) | MOF、沸石等多孔材料的吸附，蒙特卡洛采样 | 登录节点准备输入和读取结果，计算用 yskit 的单节点 CPU 模板提交 |
| [VASP](vasp.md)、[QE](qe.md)、[ABACUS](abacus.md)、[CP2K](cp2k.md) | 周期电子结构、SCF、弛豫、能带、响应。QE 区别 pw.x、ph.x、neb.x 等组件，ABACUS 区别 PW 与 LCAO。VASP 普通、VTST、溶剂、HDF5 等按实际版本/架构选 | 计算用所选 CPU/GPU 的 Slurm 模板 |
| GPAW、SIESTA | GPAW 实空间/LCAO/PW。SIESTA 的局域轨道、电极与 TranSIESTA/TBtrans | 选已部署的 8173M CPU 构建，MPI 或 MPI+OpenMP 以模板为准 |
| [Gaussian](gaussian.md)、[ORCA](orca.md)、[REST](rest.md)、xTB、CREST、Molclus | 分子量化、构象及团簇搜索。REST 读 ctrl.in，Molclus 可以调用 xTB 等后端 | 计算走 Slurm。Gaussian 先在 yskit 选“安装到个人目录”，个人 CPU 模板使用节点本地 scratch。不能假设存在公共 Gaussian module。REST 的 num_threads 与每任务 CPU 数匹配。ORCA 调用模板中配置的程序，让 ORCA 自行管理并行 |
| [Materials Studio](materials-studio.md) | 客户端导出输入，Linux 后端按 CASTEP、DMol3、Forcite 等实际模块读文件 | yskit → 第一性原理计算 → Materials Studio → 2024 → 对应模块。按模板检查输入。重算不同体系使用独立目录。公共说明在 /public/software/materials-studio/2024/README.md |
| [LAMMPS](lammps.md)、[GROMACS](gromacs.md)、[GPUMD](gpumd.md)、SPPARKS | 经典/机器学习势 MD、生物分子 MD、NEP、动力学蒙特卡洛 | 模拟走 Slurm。LAMMPS 选择 CPU、GPU 包、KOKKOS 或 LAMMPS-DeePMD。GROMACS 区别 thread-MPI、外部 MPI。GPUMD 按 GPU 构建运行 |
| [DeePMD-kit](deepmd-kit.md)、[MACE](mace.md)、[MatterSim](mattersim.md)、[MatterGen](mattergen.md)、[Calorine](calorine.md)、PFD-kit、[DP-GEN](dpgen.md)、[DPGEN2](dpgen2.md)、[USPEX](uspex.md)、ATAT | 势训练/推理、晶体生成、主动学习、结构搜索、合金团簇展开 | 单个结构格式检查可轻量操作。训练、采样、反复预测、批量候选、后端标注走 Slurm。DP-GEN 用 yskit 生成各阶段配置。MatterSim 支持 CPU/GPU。MatterGen 1.0.3 现有核时 P100/V100 单卡生成模板，个人能用的套餐模板要单独查。不要用外部数据集替换客户模型或输入 |
| PLUMED、Moltemplate、Packmol | 增强采样、LAMMPS 建模、初始堆积 | 小输入准备可在登录节点。PLUMED 与 LAMMPS/GROMACS 联动、长轨迹 driver 或大规模建模走 Slurm |
| [Phonopy](phonopy.md)、[phono3py](phono3py.md)、Phonopy-Spectroscopy、[ALAMODE](alamode.md)、hiPhive、[thirdorder](thirdorder.md)、fourthorder、FourPhonon、[ShengBTE](shengbte.md)、TDEP | 位移、力常数拟合、声子和热输运 | 小结构、位移或简单绘图可在登录节点。力计算、密网格、拟合和 BTE 求解走 Slurm。ALAMODE 的 alm 与 anphon 并行能力不同，分别选模板 |
| [Wannier90](wannier90.md)、[WannierTools](wanniertools.md)、LOBSTER、Hefei-NAMD、AMSET、BoltzTraP2 | Wannier 化、拓扑、键合分析、非绝热动力学、载流子输运 | 生产投影、传播、积分、密集插值和大规模分析走 Slurm。小输入准备/读图在登录节点。确认上游波函数、投影基组与下游工具兼容 |
| [VASPKIT](vaspkit.md)、qvasp、VTSTScripts、VASPBERRY、VASPTool、py4vasp、[ASE](ase.md)、Atomkit、Atomsk、pymatgen、sisl | 晶体和输入转换、k 路径、NEB 插值、VASP 输出处理和脚本编排 | 小型前后处理在登录节点。调用计算器、批处理、Berry 网格积分和大文件分析走 Slurm。VTST 脚本与编译进 VASP 的 VTST 补丁是两种入口 |
| [Bader](bader.md)、[critic2](critic2.md)、gibbs2、Multiwfn（multiwfn_nogui）、OVITO、GPUMDkit | 电荷拓扑、热力学、波函数、轨迹与 NEP 数据 | 小文件查看可在登录节点。体密度分区、大范围扫描、长轨迹、并行预测走 Slurm |
| Codex、herdr、cc-switch、proxy。oneAPI、NVHPC、Open MPI、HPC-X、CUDA、Miniconda3、Apptainer/Singularity | 助手、终端、编译器、MPI/容器或解释器环境 | 编辑、编译及环境查询可在登录节点，实际并行计算和容器中的 GPU 命令同样由 Slurm 分配资源 |

## 没有同名 module 的工具

查询 `lookup.py env 包名` 会检查 /public/toolkit/miniconda3/envs 各公开环境的 Conda 与 Python 安装元数据，不导入库。用返回前缀的 bin/python 确认版本。运行模板可能使用其他专属环境，优先按对应模板。例如 dpdata 可用 gpumdkit-1.5.8 的 Python，MDAnalysis 可用 qvasp-2.26 的 Python。spglib、SeeK-path、symfc、SUMO 等按安装包与具体教程定位。一个依赖库可以同时随多个应用安装。拿到库名不等于能用该名称 module load。GPUMDkit 与 GPUMD 的执行入口不同。插件/扩展（Libxc、VASPsol、OPTCELL、VTST 等）按宿主已编译的版本查。多个程序叫“GPU 版”也可能使用不同的 MPI 运行时。

```bash
/public/toolkit/miniconda3/envs/gpumdkit-1.5.8/bin/python -c 'import dpdata; print(dpdata.__file__)'
```

长脚本把同一解释器路径写进 sbatch。新软件尚无官网专题时查 `module help 完整模块名`、/public/software/软件/版本/ 内的公共说明，以及 yskit 匹配的脚本，再说明已验证范围。[新用户快速上手](https://yuansuan.top/docs/#getting-started) · [软件性能实测](https://yuansuan.top/docs/#software-performance)

## Apptainer 环境检查

2026-12-12 核查时，`cpu-8173m` 的全部在线节点都已安装 Apptainer 1.5.5，并通过普通权限 SIF 容器启动测试。`singularity/1.5.5` 使用相同运行时。本次核查只覆盖当时在线的 CPU 节点。模块文件在共享目录，`/usr/bin/apptainer` 则安装在各节点本地。

诊断某个作业时可在副本中、计算命令前加入下列检查，在实际分配的计算节点记录版本。MS 的正常提交脚本已经处理环境，平时不必添加。

```bash
hostname
module load apptainer/1.5.5
command -v apptainer
apptainer --version
```

若看到“当前节点尚未安装 Apptainer 运行时”或找不到 `/usr/bin/apptainer`，将作业号、节点名和错误日志交给技术支持。若版本正常，再看镜像路径、读权限、绑定目录和程序日志。[容器作业教程](https://yuansuan.top/docs/apptainer-cpu-sif/)
