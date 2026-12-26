# slurm使用指南

[官网原文](https://yuansuan.top/docs/manage-work/) · [技术支持](index.md#技术支持)


在鸢算科技 HPC 集群，先登录 `login01`，准备输入文件，再通过 Slurm 把计算交给计算节点。第一次使用，可以从下面的 CPU 小作业开始：它没有软件依赖，运行后会把作业号、计算节点名和工作目录写入自己的文件。

## 1. 我在哪里操作，应该选哪个分区？

**登录节点**是打开终端、编辑文件和提交作业的地方。**计算节点**是真正运行程序的服务器。Slurm 把同类资源编成**分区**。每次提交的**作业**都有一个作业号，后续查状态、看日志和取消都用这个号码。

<span id="提交前核对资源"></span>

先在登录节点执行：

```bash
hostname -s
yskit
sinfo
sinfo -N -p cpu-8173m
sinfo -p gpu-8p100-hs -o '%P %a %l %D %t %G'
```

`yskit`，选择「查询本人账户状态」 查看自己的用户类型、余额和套餐；`sinfo` 查看集群资源。先确定自己有权使用哪个分区，再看里面有哪些资源。[账号类型与计算资源](cluster-usage-guide.md)

| 想用的资源 | 分区 | 脚本怎么写 |
| --- | --- | --- |
| 8173M CPU，核时用户或有核时余额的套餐用户 | `cpu-8173m` | 单节点有 56 核，按整节点计费 |
| P100 或 V100 16 GB，核时用户 | `gpu-8p100-hs`、`gpu-8v100-16g-hs` | 单卡分别写 `--gres=gpu:p100-16g:1`、`--gres=gpu:v100-16g:1` |
| P100 或 V100 32 GB，对应型号的有效套餐 | `gpu-8p100-tc`、`gpu-8v100-32g-tc` | 使用默认账户，按订阅的型号和卡数申请；V100 32 GB 单卡写 `--gres=gpu:v100-32g:1` |

`sinfo` 默认输出中，`PARTITION` 是分区名，星号标出默认分区；`AVAIL` 是分区是否开放；`TIMELIMIT` 是分区时限；`NODES` 和 `NODELIST` 是同一状态的节点数及名称。一个分区可能占多行。读 `STATE` 时，`idle` 表示空闲，`mix` 表示部分资源已分配，`alloc` 表示节点已分配，`drain/drng` 表示停止接收新作业或正在排空，`down` 表示不可用。GPU 节点处于 `mix` 时还可能接收作业，要看剩余卡数、CPU 和内存能否同时满足申请。

## 2. 第一次提交：让计算节点写一份结果

在登录节点逐段执行。第一段创建一个新的练习目录和提交脚本。这个例子最多运行两分钟；小程序只运行一次，CPU 分区仍按实际占用的整节点时间计费。

```bash
mkdir -p ~/slurm-demo
cd ~/slurm-demo
mkdir -p cpu-first
cd cpu-first
cat > hello.slurm <<'EOF'
#!/bin/bash
#SBATCH --job-name=hello-cpu
#SBATCH --partition=cpu-8173m
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --time=00:02:00
#SBATCH --output=hello-%j.out

set -eu
printf 'job=%s\n' "$SLURM_JOB_ID"
printf 'node=%s\n' "$(hostname -s)"
printf 'workdir=%s\n' "$PWD"
EOF
cat hello.slurm
bash -n hello.slurm
```

`bash -n` 成功时没有输出。接着提交一次，把返回的作业号存为变量。下面几段在同一个终端执行。如果使用普通的 `sbatch hello.slurm`，终端会显示类似 `Submitted batch job 12345`；两种提交方式任选一种即可。

```bash
jobid=$(sbatch --parsable hello.slurm)
echo "$jobid"
squeue -j "$jobid"
```

待作业结束，再执行：

```bash
cat "hello-${jobid}.out"
sacct -X -j "$jobid" --format=JobID,JobName,Partition,State,Elapsed,ExitCode
```

结果文件示意如下。实际作业号、节点名和路径随你的作业而变。

```text
job=12345
node=8173m-006
workdir=/public/home/demo/slurm-demo/cpu-first
```

其中 `node` 是执行脚本的计算节点。这个作业很短，查询时可能已经离开 `squeue`，用 `sacct` 查历史即可。提交成功后可以断开 SSH，批处理作业会继续运行。下次登录要先回到提交目录，把实际编号重新赋给 `jobid`。

## 3. 怎样读脚本，怎样申请一张 GPU？

CPU 分区 `cpu-8173m` 每节点主机内存默认和上限均为 180 GiB，通常省略内存选项。作业超限可能被终止，见[步骤与内存检查](../cluster.md#cpu-内存和超限排查)。

<span id="slurm参数对照"></span>

脚本由三部分组成：第一行选 Shell，接下来的 `#SBATCH` 行向调度器申请资源，随后才写 `module load` 和程序的运行命令。所有 `#SBATCH` 都放在第一条可执行命令前。Slurm 会展开日志名里的 `%j`；这些指令里写的 `$HOME` 等 Shell 变量不会自动展开。

| 脚本指令 | 读法 |
| --- | --- |
| `-J` / `--job-name`，`-p` / `--partition` | 给作业命名，指定提交的分区 |
| `-N` / `--nodes`，`-n` / `--ntasks` | 节点数、总任务数；MPI 程序通常每个任务对应一个进程 |
| `--ntasks-per-node`，`-c` / `--cpus-per-task` | 每台节点上的进程数、每个进程申请的 CPU 数。支持混合并行的软件可用 28 个 MPI 进程 × 每进程 2 个 OpenMP 线程来使用一台 56 核节点 |
| `--gres=gpu:型号:数量` | 每台节点申请几张指定型号的 GPU；分区、型号、程序版本三者要匹配 |
| `--mem`、`--mem-per-gpu` 或 `--mem-per-cpu` | 分别按节点、GPU 或 CPU 申请主机内存，选一种写。P100 两分区及 V100 16 GB 核时分区每卡默认 16G，最多 32G。另有[整机上限](../cluster.md#gpu-作业主机内存)。显存由显卡型号决定 |
| `-t` / `--time` | 作业最长运行时间；例如 `01:30:00` 为 1 小时 30 分钟 |
| `-o` / `--output`，`-e` / `--error` | 标准输出和标准错误文件名。只设置 `--output` 时，普通批处理作业默认将两者写入同一文件 |

下面是**核时用户申请一张 P100** 的完整练习。程序只查询 Slurm 分配的计算节点和可见 GPU。需要使用其他型号时，先对照第 1 节，同时改分区和型号。

```bash
mkdir -p ~/slurm-demo/gpu-first
cd ~/slurm-demo/gpu-first
cat > gpu-info.slurm <<'EOF'
#!/bin/bash
#SBATCH --job-name=gpu-info
#SBATCH --partition=gpu-8p100-hs
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --gres=gpu:p100-16g:1
#SBATCH --time=00:02:00
#SBATCH --output=gpu-%j.out

set -eu
hostname -s
printf 'CUDA_VISIBLE_DEVICES=%s\n' "${CUDA_VISIBLE_DEVICES:-}"
nvidia-smi --query-gpu=name,memory.total --format=csv
EOF
bash -n gpu-info.slurm
gpujob=$(sbatch --parsable gpu-info.slurm)
echo "$gpujob"
squeue -j "$gpujob"
```

作业结束后运行 `cat "gpu-${gpujob}.out"` 查看型号和显存，运行 `sacct -X -j "$gpujob" --format=JobID,State,AllocTRES%65` 查看实际分配。保留 Slurm 设置的 `CUDA_VISIBLE_DEVICES`。

## 4. 提交实际软件：用 yskit 复制 VASP 模板

<span id="使用公共模板提交"></span><span id="从准备输入到检查输出"></span>

在已准备好 VASP 输入的目录操作。核时用户运行 VASP 6.6.1 普通版时，输入 `yskit`，依次选择「VASP → 6.6.1 → 复制 Slurm 脚本 → 核时用户 → 普通版」，再选对应平台和脚本。已有同名脚本时，先核对手中的版本。[yskit使用指南](yskit-guide.md)

```bash
pwd
ls -lh INCAR POSCAR POTCAR KPOINTS
yskit
```

以下两条路线按实际平台**任选一条**。选 8173M 后，在同一目录执行：

```bash
script=sub_vasp_6.6.1_8173m.sh
cat "$script"
bash -n "$script" && sbatch --test-only "$script"
```

选 P100 后，在同一目录执行：

```bash
script=sub_vasp.6.6.1_p100.sh
cat "$script"
bash -n "$script" && sbatch --test-only "$script"
```

CPU 模板申请一整台节点、56 个 MPI 进程并加载 `vasp/6.6.1-8173m`；P100 模板申请一张 P100、一个 MPI 进程并加载 `vasp/6.6.1-p100`。保留对应模板内的 MPI 启动行。`--test-only` 只检查调度请求，不执行 VASP。检查通过、输入文件无误后，正式提交并记下作业号：

```bash
jobid=$(sbatch --parsable "$script")
echo "$jobid"
squeue -j "$jobid"
```

启动后，`tail -f "${jobid}.out"` 可跟踪作业日志，`Ctrl+C` 退出查看。计算结束后用 `tail -n 20 OSZICAR` 查看迭代，`tail -n 30 OUTCAR` 查看结束信息，再按算例目标检查是否收敛。多卡作业还要同步调整 MPI 进程数和软件并行参数。[CPU 与 GPU 并行设置](https://yuansuan.top/docs/parallel-resources/)

## 5. 我的作业在哪？为什么还在排队？

<span id="查询运行与排队原因"></span><span id="任务一直排队怎么判断原因"></span>

```bash
squeue -u "$USER" -o '%.18i %.18P %.16j %.2t %.10M %.4D %R'
squeue -u "$USER" -p cpu-8173m
scontrol show job "$jobid"
```

第一条命令按顺序显示作业号、分区、作业名、状态、已运行时间、节点数和节点名或排队原因。下面是同一类查询的示意：

```text
             JOBID          PARTITION             NAME ST       TIME NODES NODELIST(REASON)
             12345          cpu-8173m        hello-cpu PD       0:00     1 (Resources)
             12346       gpu-8p100-hs         gpu-info  R       0:03     1 8p100-005
```

| 看到的状态或原因 | 怎么理解，下一步做什么 |
| --- | --- |
| `PD (Resources)` | 在等待当前请求的资源。检查是否要求同一台节点同时提供多张 GPU、足够的 CPU 和内存 |
| `PD (Priority)` | 有更高优先级的作业先调度。保留队列位置，重复提交会产生新作业 |
| `PD (QOSMaxJobsPerUserLimit)` | CPU 8173M 和 V100 16 GB 核时分区各自最多同时运行 10 个作业，按用户跨账户计数。用 `squeue -r -u "$USER" -t RUNNING -p 分区名` 查正在运行的数组元素和普通作业 |
| `PD (Assoc…Limit)` 或 `PD (QOS…Limit)` | 账户或服务质量限额正在起作用。套餐用户还要核对已用卡数及本人订阅，即使分区有空卡也可能需要等 |
| `PD (JobHeldUser)` | 作业被用户暂缓；确认可以开始时执行 `scontrol release "$jobid"` |
| `R` / `CG` | 正在运行 / 正在收尾。最后一列显示分配到的计算节点 |
| 提交时直接提示账户或分区无效 | 请求尚未进入队列。打开 `yskit`，选择「查询本人账户状态」 核对账户、余额或套餐，再核对脚本分区与 GPU 型号 |

在 `scontrol show job` 中，`JobState`、`Reason` 解释当前状态，`NodeList` 是分配到的节点，`WorkDir`、`StdOut`、`StdErr` 可定位工作目录和日志。要了解某台节点，可在登录节点运行 `scontrol show node 8173m-006`，将名称换成作业实际使用的节点。

## 6. 暂缓、放行或取消自己的作业

<span id="读取输出与取消任务"></span>

仅想让**仍在排队**的作业晚些启动，可以在启动前暂缓，准备好后放行。暂缓不能用来暂停已经运行的计算。

```bash
squeue -j "$jobid"
scontrol hold "$jobid"
squeue -j "$jobid"
# 准备好继续排队时执行
scontrol release "$jobid"
```

确定要取消某个排队或运行中的作业时，先核对作业号、名称和所属用户，再执行以下命令。运行中的程序可能来不及写完结果。

```bash
squeue -u "$USER" -j "$jobid"
scancel "$jobid"
sacct -X -j "$jobid" --format=JobID,JobName,State,ExitCode
```

如记录仍显示运行或正在收尾，稍后再查。修改本地脚本不会改变已经提交的副本；重新提交前，先确认旧作业已结束，避免两个作业同时写同一目录。

## 7. 需要临时进计算节点：srun 与 salloc

批量计算用 `sbatch`。如果只想让调度器分配资源执行一条命令，可以直接用 `srun`。下面在 CPU 分区申请一次短作业，终端会等到节点可用，打印计算节点名后自动释放资源。交互分配同样按分区规则计费。

```bash
srun -p cpu-8173m -N 1 -n 1 -t 00:02:00 hostname -s
```

如果要连续测试几条命令，先用 `salloc` 取得一份资源分配，再用 `srun` 进入计算节点。看到分配成功后，按顺序操作：

```bash
salloc -p cpu-8173m -N 1 -n 1 -t 00:10:00
echo "$SLURM_JOB_ID"
srun --pty bash -l
hostname -s
pwd
exit
# 现在回到了 salloc 启动的 shell；再次退出以释放分配
exit
```

第一次 `exit` 离开计算节点上的交互 Shell，第二次结束这次分配。回到原登录终端后，用 `squeue -u "$USER"` 确认资源已释放。

## 8. 作业离开队列后，怎样看结果和排错？

<span id="结束后核对两层结果"></span><span id="排队与报错"></span><span id="作业启动后立即结束怎么查"></span><span id="gpu-报错是否都是驱动问题"></span><span id="作业通知与退出状态"></span><span id="微信提醒的现状"></span><span id="保存程序的退出状态"></span>

```bash
# 查近期自己的作业
sacct -X -u "$USER" -S "$(date -d '7 days ago' +%F)" --format=JobID,JobName,Partition,State,Elapsed,ExitCode
# 查某个作业及各作业步骤
sacct -j "$jobid" --format=JobID,State,ExitCode,Elapsed,AllocCPUS,MaxRSS
```

| 最终状态或现象 | 先查什么 |
| --- | --- |
| `COMPLETED`、`ExitCode=0:0` | 批脚本正常退出，再打开程序自身的结果文件检查是否完成预期步骤。自写脚本时，应把计算程序的退出码传给 Slurm，可将程序命令作为脚本的最后一条命令 |
| `FAILED` 或启动后很快结束 | 查作业日志里的**第一条错误**，再检查提交目录、输入文件大小写、版本和 MPI 启动方式 |
| `OUT_OF_MEMORY` | 检查主机内存申请、MPI 进程数及步骤记录中的 `MaxRSS`（有采样才会显示）。应用报 CUDA out of memory 时，另查每张卡的显存 |
| `TIMEOUT` | 对照脚本的 `--time` 和实际运行时长；有可用检查点时，按软件的续算方法恢复 |
| `CANCELLED` | 作业被取消；若非本人操作，核对账户状态并带作业号联系工作人员 |
| 没有看到预期日志 | 排队时通常还没有输出文件。运行后到提交目录按脚本的 `--output`、`--error` 找；普通脚本未指定这两项时，默认日志通常是 `slurm-作业号.out` |

<span id="提问或报障时提供哪些信息"></span>

门户「我的作业」也能查询状态。报障时请提供**作业号、提交目录、实际脚本名、软件版本和第一处报错附近的日志**。这些信息可以帮助工作人员判断问题是发生在提交、调度、程序启动还是计算过程中。
