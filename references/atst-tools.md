# ATST-Tools 2.3.3 使用指南

用于过渡态搜索、路径优化和振动分析。登录节点只准备输入、检查配置和分析结果。计算请通过 Slurm 提交。两个模块任选其一，提交脚本自动加载所需的软件。

## 运行一个 ABACUS 硅示例

在空目录运行以下命令。

```bash
module load atst-tools/2.3.3
atst --version
yskit
```

在「第一性原理计算 → ATST-Tools → 2.3.3」选「复制 YAML 示例」。返回终端后进入示例目录。

```bash
cd atst-abacus-example
cp neb-cpu.yaml neb.yaml
vim neb.yaml
atst config validate neb.yaml
atst run --dry-run neb.yaml
yskit
```

再次进入同一菜单，选「复制 Slurm 脚本」，选择自己的用户类型、8173m 和文件名以 8173m.sh 结尾的脚本。

```bash
cat sub_atst_2.3.3_abacus_8173m.sh
sbatch sub_atst_2.3.3_abacus_8173m.sh
squeue -u "$USER"
```

作业结束后阅读 atst-作业号.out，执行以下命令查看最后五步的最大力和势垒。

```bash
atst neb summary neb.traj --n-max 1 --tail 5
```

--n-max 填中间构型数，不含初态和末态。summary 中的 max_force_eV_per_A 是轨迹中原子力的最大值。NEB 优化器使用沿路径处理后的力，两者可能不同。请将 atst-作业号.out 中优化器最后一步的 fmax 与 YAML 中的阈值比较，并检查是否有未收敛警告。仅有轨迹文件或作业正常退出不能证明已收敛。示例是 Si₂ 微小位移，只用来熟悉操作，不能作为实际材料的迁移势垒。

## 更换计算资源

- 默认 CPU 脚本逐个计算构型，使用 ABACUS 3.10.1，parallel 为 false，mpi 为 28，omp 为 2。
- 单卡 P100 或 V100 在新目录复制 neb-gpu.yaml 为 neb.yaml，选择对应卡型的脚本。使用 parallel 为 false，mpi 为 1，omp 为 2。核时用户选 hs，套餐用户按有效套餐选 tc。
- 两个中间构型并行的 CPU 示例用 neb-cpu-2images.yaml 和以 2images.sh 结尾的脚本，parallel 为 true，每个构型 mpi 为 1、omp 为 2。分析时用 --n-max 2。请勿混用这两种 CPU 脚本。
- 提交脚本首部 INPUT="neb.yaml" 可改为自己的配置文件名。不同任务使用独立目录。

## 换成自己的体系

准备原子对应、晶胞一致的初末态。下面命令插入 3 个中间构型。周期体系请保留晶胞和周期边界信息，检查插值路径、原子排序与约束。

```bash
atst neb make IS.xyz FS.xyz 3 -o chain.traj --method linear
vim neb.yaml
```

将 init_chain 改成 chain.traj。ABACUS 用户按元素替换赝势、数值轨道和目录，并调整基组、截断能、K 点和收敛阈值。也可用 AbacusCopilot 任务 3301 或 3302 准备路径，再用 3303 生成 neb.yaml。3303 不覆盖已有 neb.yaml，不改个人提交脚本。检查配置和实际赝势、轨道路径后从 yskit 获取脚本。

## 使用 DeePMD 势函数

在干净终端执行以下命令。

```bash
module load atst-tools/2.3.3-deepmd
yskit
```

选择 ATST-Tools → 2.3.3-deepmd → 复制 YAML 示例。进入 atst-deepmd-example，准备 chain.traj 和自己的模型。将 neb-cpu.yaml 或 neb-gpu.yaml 复制为 neb.yaml，用 vim 修改 model 为实际 .pth 或 .pb 文件路径。核对元素、单位和模型适用范围。示例不含势函数。

此模块使用集群源码版 DeePMD-kit 3.2.0。CPU 模板用 1 进程 8 线程，单卡模板用 1 进程 2 线程。按上面步骤校验 YAML，然后复制对应的 deepmd 提交脚本并用 sbatch 提交。

## 实测范围

ABACUS 3.10.1 和 3.11.0-beta15 已做 8173m、P100、V100 单节点短算例。默认脚本用 3.10.1。DeePMD 两种模型格式均做过短算例。不得将命令执行成功等同于科学收敛，也不要把单卡测试当作多卡加速依据。
