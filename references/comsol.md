# COMSOL Multiphysics 6.4.0.429

在 login01 新建独立算例目录，准备好 MPH 文件和外部数据。运行 `yskit comsol --guide` 看要求，`yskit comsol` 选版本并复制脚本。也可从「工程仿真（CAE） → COMSOL Multiphysics」进入。模板加载 `comsol/6.4.0.429`，在计算节点批处理。确认所用物理场、研究和求解器的许可可用。

| 资源 | 脚本 | 适用账户 |
|---|---|---|
| 8173M CPU，56 核 | `sub_comsol_cpu.sh` | 两类账户均扣核时 |
| P100 16 GB | `sub_comsol_p100-16g.sh` | 核时或对应套餐 |
| V100 16 GB | `sub_comsol_v100-16g.sh` | 核时 |
| V100 32 GB | `sub_comsol_v100-32g.sh` | 对应套餐 |

GPU 模板都用 1 张卡、2 个 CPU 核。主机内存按[分区规则](cluster.md#gpu-作业主机内存)分配。模型未配置 GPU 求解器时，先用 CPU 建立基线。

1. 使用 GPU 前，在模型的求解器配置中确认直接求解器选择了 NVIDIA cuDSS，且要运行的研究步骤实际调用它。保存模型。只申请显卡不会改变求解器。
2. 默认输入为 `model.mph`。文件名不同可以作为参数传入，有空格时加引号。选其中一种资源提交，避免同时改写同一结果。

```bash
# CPU 示例
sbatch sub_comsol_cpu.sh "我的模型.mph"
```

```bash
# 已配置 cuDSS 的 V100 16 GB 核时示例
sbatch sub_comsol_v100-16g.sh "我的模型.mph"
```

3. 查看 `comsol-作业号.log`、标准输出和错误输出，确认有新生成的 `模型名-作业号.mph`。GPU 脚本会检查 `Using cuDSS`。找不到时核对研究步骤、求解器选择和日志语言。`-np` 表示 CPU 线程数。核查收敛、目标物理量并与 CPU 基线比较。

CPU 和 V100 16 GB 单卡有求解记录，V100 16 GB 已用母排模型完成 MPH 批处理。P100 的 MPH 模板、套餐 GPU、多卡、多节点及其他物理场组合需另行测试。
