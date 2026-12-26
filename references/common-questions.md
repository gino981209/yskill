# 常见问题与第一步检查

| 用户的问题 | 先做什么 | 去哪里看步骤 |
|---|---|---|
| 第一次登录，Windows 怎样传输入文件？ | 确认 Linux 用户名。MobaXterm 安装包先解压，再安装；建立 SSH 会话，主机填 `hpc.yuansuan.top`、端口填 `60001`。用左侧文件栏上传，到终端用 `pwd` 和 `ls` 确认位置。 | [登录和文件传输，有逐步截图](handbook/login.md) |
| 我能用哪个 GPU 分区？ | 运行 `yskit` 并选择「查询本人账户状态」，先看用户类型，再核对账户余额或套餐的型号、卡数和有效期。核时 GPU 用对应 hs 分区，套餐 GPU 用本人有效订阅对应的 tc 分区；套餐用户也可用有余额的账户提交 CPU 作业。 | [账号类型与计算资源](handbook/cluster-usage-guide.md) |
| 单卡 64G 为什么被拒？ | P100 核时、P100 套餐、V100 16 GB 核时的主机内存默认每卡 16G，最多 32G。单卡可省略内存选项或按需写 `#SBATCH --mem=32G`。核对程序实际需求，多卡还受整机容量限制。 | [GPU 作业主机内存](cluster.md#gpu-作业主机内存) |
| 我的作业为什么一直排队？ | 先用下方命令查本人作业的分区和等待原因。若显示 `Priority`，看调度优先级；`Resources` 表示请求暂时无法分配；`QOSMaxJobsPerUserLimit` 提示核对本人正在运行的作业数。`cpu-8173m` 和 `gpu-8v100-16g-hs` 各自每用户最多同时运行 10 个作业，跨账户合计。套餐还要分别核对所购卡数、已用卡数与分区空闲资源。 | [Slurm 查询与排错](handbook/manage-work.md) |
| 我还有余额，为什么提交被拒？欠费会停哪些作业？ | 若提交时直接报错，先读提交错误，再用 `yskit` 并选择「查询本人账户状态」 核对这次指定的 Slurm 账户。对该账户，余额 ≤0 时禁止新核时作业并取消核时排队作业，余额 ≤−2000 时取消运行中的核时作业。套餐 GPU 单独按订阅判断。 | [账户及计费规则](handbook/cluster-usage-guide.md) · [门户账单截图](handbook/hpc-login.md) |
| GPU 套餐到期时，正在运行的作业也会被取消吗？ | 用 `yskit` 并选择「查询本人账户状态」 检查本人在该分区是否还有有效套餐。最后一份到期后，该分区禁止提交新作业，系统每分钟检查并取消本人在该分区排队和运行中的作业。若同分区还有有效套餐，作业可继续运行或排队。 | [套餐到期规则](handbook/cluster-usage-guide.md#套餐到期以及另外使用-cpu) |
| CPU 作业内存超限怎么办？ | 每节点默认和上限均为 180G。查作业步骤和错误日志，再调整程序内存、进程数和数据副本。 | [内存排查](cluster.md#cpu-内存和超限排查) |
| MPI 一启动就退出怎么办？ | 先核对第一条报错、程序路径和模板的模块加载顺序。 | [MPI 启动失败](cluster.md#mpi-启动失败) |
| CPU 只申请 8 核，为什么扣了 56 核时？ | 核对实际占了几台 8173M 节点和多久。整节点占用一小时为 56 核时，排队时间不收费。在门户消费记录中用作业号找该作业总扣费。 | [计费公式](handbook/cluster-usage-guide.md) · [消费账单](handbook/hpc-login.md) |
| Gaussian 怎么把输入换成 water.gjf？ | 完成个人安装，进入算例目录。下面是可直接照用的两种提交方法，二选一。 | [yskit 的 Gaussian 安装入口](handbook/yskit-guide.md) · [Gaussian 运行与调优](gaussian.md) |
| LAMMPS 用哪份脚本？ | 在算例目录运行 `yskit` → LAMMPS → 按势函数和硬件选脚本，按势函数或功能、硬件、用户类型选取。检查证据中的卡型、显存和版本；下载到本机的技能也可查询同一版选型表。 | [LAMMPS 构建与选型](lammps.md) |
| 软件已加载，应该在哪里运行？ | 登录节点可做轻量的输入准备和结果分析。多核、长时间或 GPU 计算用 yskit 复制匹配的模板，通过 Slurm 提交。 | [module 使用指南](handbook/module.md) · [yskit 使用指南](handbook/yskit-guide.md) |
| 空间不足或找不到输出文件？ | 先用 `yskit` 并选择「查询本人账户状态」 查个人配额，`pwd`、`ls -lh` 查自己的算例目录，再从作业信息核对工作目录与输出路径。Gaussian 的 scratch 在分配节点本地，持久结果从提交目录取。 | [Linux 基础命令](handbook/linux-command.md) · [门户文件管理](handbook/hpc-login.md) |
| 我看到的菜单或脚本和说明不一样？ | 核对技能版本、软件模块版本，以及本人目录中的脚本是否为以前的副本。可在新的空目录用 yskit 再复制一份比较。 | [版本与下载入口](https://yuansuan.top/docs/yskit-guide/#yskill) |

## 查排队作业

在登录节点运行。第二条中的 12345 换成本人的实际作业号；重点看 Partition、Account、JobState、Reason 和请求资源。提交当场被拒时可能没有作业号，保留终端原始报错即可。

```bash
squeue -u "$USER" -o "%.18i %.18P %.10T %.10M %R"
scontrol show job 12345
# 进入后选「查询本人账户状态」，查完退出菜单
yskit
```

## Gaussian 换输入文件

在有 `water.gjf` 的算例目录运行 `yskit`，选择 Gaussian → 16-C.01 → 复制 Slurm 脚本，再选择自己的用户类型。先看脚本全文。

```bash
cat sub_gaussian_8173m.sh
```

只改这一次，提交时直接带文件名：

```bash
sbatch sub_gaussian_8173m.sh water.gjf
```

要把它作为默认值，运行 `vim sub_gaussian_8173m.sh`，按 `i`，把顶部“文件设置”中的一行改成 `INPUT_FILE="water.gjf"`。按 Esc，输入 `:wq` 并回车，再运行 `sbatch sub_gaussian_8173m.sh`。命令行传入的文件名优先。若脚本没有这行设置，可用第一种方法，或在新的算例目录复制新版。
