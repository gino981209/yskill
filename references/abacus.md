# ABACUS 的基组、求解器与 CPU/GPU 选择

## 在相同计算方法下比较布局

在独立副本准备 INPUT、STRU、KPT、实际赝势，LCAO 还需数值轨道。分别固定 basis_type、ks_solver、k 网格、初始电荷和精度。8173M 用公共 oneAPI/Intel MPI/MKL 构建，从 28 MPI × 2 线程起，与 56×1 对照。单 P100/V100 用公共 GCC/CUDA 构建，从 1×2 起。如扩到 2/4 卡，核对实际程序对该基组、求解器和卡数的支持及每卡映射。

在 `INPUT` 中按作业设置 `device cpu` 或 `device gpu`，提交后在标准输出的 `RUNNING WITH DEVICE` 行确认实际设备。

## 读取实测结果

读 `OUT.*/running_scf.log` 的迭代数、最终能量和时间表。下表是本站 ABACUS 3.10.1 的 Si216、Γ 点样例，每个配置测一次，从 MPI 启动计至程序退出。同一行内比较 CPU 与 GPU。

| 基组与求解器 | 8173M 单节点 56 核 | 单张 V100 16 GB |
|---|---:|---:|
| PW / CG | 7446 秒 | 981 秒 |
| LCAO / ELPA | 74 秒 | 184 秒 |

PW 在这个例子里用单卡较快，LCAO 用 CPU 较快。Si216 的 PW 换成 2×2×2 网格后，实测单 V100 16 GB 显存不足。回答用户前应先确认基组、求解器、k 网格和卡的显存。[ABACUS 编译器、六种规模与多卡实测](https://yuansuan.top/docs/abacus-compiler-performance/)
