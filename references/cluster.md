# 账号、硬件与运行位置

用户可通过 SSH 或 SFTP 连接 hpc.yuansuan.top 的 60001 端口。在 login01 登录后，准备输入、编辑、短时单进程分析、复制提交脚本、查询结果。并行、持续占用 CPU、GPU、大内存或大量 I/O 的工作用 Slurm。典型用户主目录在 /public/home，/public 是以 ZFS 为底层、经 NFS/RDMA 提供的共享空间，节点间使用 IB 互联。将长期结果写回自己的共享目录。/tmp 为节点本地，只在对应计算节点可见。Gaussian 的公共 CPU 模板在单节点创建本地 scratch。多节点工作需要明确区分共享输入与各节点本地临时文件。避免把大量高频小临时文件都写到共享目录。默认个人配额 500 GB，以实际账号为准。

## 登录后先看什么

```bash
yskit status
sinfo -o '%P %a %D %t %G'
scontrol show partition cpu-8173m
squeue -u "$USER" -o '%.18i %.18P %.10T %.10M %R'
```

Linux 用户是登录和作业身份，Slurm account 是计费账户。一个人可关联多个账户，多个用户可共享同一余额。核时作业选有余额且有权使用的账户，必要时在脚本内写 `#SBATCH --account=实际账户名`。套餐绑定用户名，套餐 GPU 作业用本人默认账户。核时用户只要有一个关联账户余额大于零，用户状态就正常。套餐用户只要本人有有效 GPU 套餐，或有一个关联账户余额大于零，用户状态就正常。只有套餐、账户零余额，也能用所购 GPU。某个具体核时账户仍按自己的余额准入。连续停用超过三个自然月进入人工处理名单。

| 分区 | 资源 | 核时用户 | 套餐用户 | 用量 |
|---|---|---|---|---|
| cpu-8173m | 双路 Xeon Platinum 8173M，整节点 56 个物理核 | 余额充足可用 | 余额充足可用 | 每节点每小时 56 核时 |
| gpu-8p100-hs | P100，16 GB/卡 | 可用 | 选所购套餐对应的 tc 分区 | 每卡每小时 24 核时 |
| gpu-8v100-16g-hs | V100，16 GB/卡 | 可用 | 选所购套餐对应的 tc 分区 | 每卡每小时 32 核时 |
| gpu-8p100-tc | P100，16 GB/卡 | 无此权限 | 本人有相应有效套餐，受订购卡数约束 | 套餐 GPU 不扣默认账户核时 |
| gpu-8v100-32g-tc | V100，32 GB/卡 | 无此权限 | 本人有相应有效套餐，受订购卡数约束 | 同上 |

所有核时分区还受所选账户余额限制。Slurm 25.11.9 的 8173M 分区启用 qos8173m，每个 Linux 用户跨账户最多同时运行 10 个 CPU 作业，数组按子任务计数，多节点作业占一个名额。本人可继续提交。达到上限时可能显示 QOSMaxJobsPerUserLimit。用户不必在脚本加 --qos。GPU 名称中的 8 表示这种节点的典型卡数。节点实际可分配卡数、CPU、内存、维护状态及剩余量随时间变化。用 `sinfo -N -p 分区 -o '%N %t %c %m %G'` 及 `scontrol show node 节点名` 查 CfgTRES、AllocTRES、State、RealMemory。多卡显存通常分开使用，4 张 16 GB 卡并非可供单张分配的 64 GB 连续显存。GPU 的配套 CPU 不另扣核时，24/32 是卡的计费权重。GPU 节点的 CPU 核也可能已被其他作业占用。GPU 脚本按模板写明 --gres 的具体型号。

核时 = 分配数量 × 上表每小时核时 × 实际占用秒数 / 3600。等待不收费，节点上准备、写盘和收尾时间计入。CPU 即使只用 8 核，独占一个节点一小时仍是 56 核时。核时余额每分钟更新。余额 ≤0 禁提并清理核时排队作业，≤−2000 清理该账户运行中的核时作业。套餐 GPU 作业按套餐有效期和卡数管理。到期清理对应套餐作业。两个套餐用户共享一个计费账户时，也各自按个人套餐检查卡数。估算金额用实际充值单价。1000–4999 元每核时 0.035 元，5000–9999 元 0.030 元，10000 元及以上 0.025 元。

## 交付一份可提交的算例

在自己的可写算例目录里运行 `yskit`，选择软件、版本、复制 Slurm 脚本、本人账号类型及平台。也可以用 `yskit copy` 逐层选择。`yskit list` 显示模板相对路径。用 `cat` 看实际脚本，检查分区、节点数、MPI、每进程线程、GPU 型号和卡数、输入名、输出名及程序启动命令。用 `vim` 修改（i 编辑，Esc 再输入 :wq 保存）。下面以核时用户的 CP2K 2026.2 CPU 模板为例，先准备好 input.inp 及其依赖文件。

```bash
yskit
cat sub_cp2k_2026.2_8173m.sh
vim sub_cp2k_2026.2_8173m.sh
sbatch sub_cp2k_2026.2_8173m.sh
squeue -u "$USER"
```

记下自己实际获得的作业号，用 `scontrol show job 作业号` 看排队原因、工作目录和输出路径，`sacct -j 作业号 --format=JobID,State,ExitCode,Elapsed,AllocCPUS,MaxRSS` 看作业及步骤。数组作业先查父 ID，再对应具体子任务。进程被 signal 9 杀死时先核对 sacct 中的 OUT_OF_MEMORY、stderr、内存申请、程序的实际内存和复制到各 MPI rank 的数据。GPU 显存不足通常还会有 CUDA 错误。区分资源不足、并发已满、优先级和程序启动后失败。需要重跑时先保留原日志并使用新目录。

[账号类型与计算资源](https://yuansuan.top/docs/cluster-usage-guide/) · [module 使用指南](https://yuansuan.top/docs/module/) · [yskit 使用指南](https://yuansuan.top/docs/yskit-guide/) · [Slurm 使用指南](https://yuansuan.top/docs/manage-work/)
