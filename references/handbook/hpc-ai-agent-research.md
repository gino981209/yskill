# 在鸢算科技HPC集群使用AI Agent辅助科研

[官网原文](https://yuansuan.top/docs/hpc-ai-agent-research/) · [技术支持](index.md#技术支持)

> 以下版本号和菜单为官网演示时的示例。当前技能版本见 `python3 /etc/codex/skills/yskill/scripts/lookup.py --version`，软件与脚本请在 login01 用 `module av` 和 `yskit` 核对。


你可以在 Windows 上对着 **DeepSeek Harness** 说“帮我看看这个作业为什么排队”，也可以登录集群，在算例目录里启动 **Codex**，让它读输出、改脚本或整理结果。两种方式都使用你自己的集群权限；AI 在登录节点准备文件和查询状态，VASP 等并行计算通过 Slurm 提交到计算节点。

| 想做什么 | 从哪里开始 |
|---|---|
| 在自己的 Windows 桌面上用中文指挥助手，通过 SSH 操作集群 | 第一部分：配置 SSH 公钥，然后在 DeepSeek Harness 新建会话 |
| 已经用 MobaXterm 或 SSH 登录，希望直接在算例目录使用 AI | 第二部分：加载 Codex；按需用 cc-switch 切换服务、用 herdr 保留终端 |

<span id="1-从-windows-登录自己的集群账号"></span>

## 第一部分：在 Windows 配置 SSH 免密登录，使用 DeepSeek Harness

### 1. 在 Windows 生成密钥，把公钥登记到集群

**图 1｜打开命令提示符。** 在自己的 Windows 电脑上按 **Win + R**，像图中一样输入 `cmd`，再按回车。接下来生成密钥和登记公钥的命令都在这个黑色窗口里运行。

![实操图 1：Windows 运行窗口中已经输入 cmd](assets/science/codex-vasp-gpu/real-windows-4cc0cea5b6ca.png)

**图 2｜生成密钥，认清要传的是哪个文件。** 在 cmd 中运行下面的命令。图中工作人员选择了 RSA 4096 位，保存位置使用默认值。提示 `Enter file in which to save the key` 时按回车，随后按提示为私钥设置口令并再次输入。若提示同名密钥已经存在，请保留原文件；已经配置过 SSH 的用户可沿用自己的密钥，后续命令中的文件名也要相应替换。

```bat
ssh-keygen -t rsa -b 4096
```

![实操图 2：cmd 中生成 RSA 4096 位密钥并显示两个文件的保存位置](assets/guides/ai-agent/02-keygen-560e2ff6a6fa.png)

看图中的两行 `has been saved in`。`id_rsa` 是私钥，留在自己的电脑；`id_rsa.pub` 是公钥，下一步只发送这个带 `.pub` 后缀的文件。

**图 3｜填写用户名、主机和端口。** 红箭头标出了这三处。下面这行已填好鸢算科技的主机名 `hpc.yuansuan.top` 和端口 `60001`。把 `YOUR_USER` 换成自己的集群用户名，再把整行复制到 cmd。竖线左边读取本机公钥，右边通过 SSH 将它追加到集群上你自己的授权文件。

![实操图 3：工作人员用红色箭头标出 SSH 公钥登记命令的三个连接参数](assets/guides/ai-agent/03-register-command-606b4a5472c8.png)

```bat
type "%USERPROFILE%\.ssh\id_rsa.pub" | ssh -p 60001 YOUR_USER@hpc.yuansuan.top "umask 077; mkdir -p ~/.ssh && chmod 700 ~/.ssh && (printf '\n'; tr -d '\r') >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"
```

**图 4｜第一次连接时，按顺序回答两个提示。** 第一个红箭头指向主机身份确认。向技术支持核对窗口显示的主机指纹，确认一致后输入 `yes` 并回车。第二个红箭头指向 `password:`，这时输入**自己的集群登录密码**并回车，屏幕不会显示字符。如果这台电脑已经信任该主机，可能直接出现密码提示。

![实操图 4：cmd 首次连接集群时确认主机并输入集群密码的两个提示](assets/guides/ai-agent/04-host-confirmation-ae98abda5460.png)

命令执行后通常直接回到 Windows 提示符。接下来用一次无需输入集群密码的连接，确认公钥已经生效。

### 2. 先验证助手能否在无人输入密码时连接

如果私钥设了口令，先让 Windows 的 SSH 代理记住它。在**管理员 PowerShell** 中执行下面两行，开启代理服务：

```powershell
Set-Service -Name ssh-agent -StartupType Automatic
Start-Service ssh-agent
```

回到自己的**普通 cmd**，执行下面一行并输入本地私钥口令。没有设置私钥口令可以跳过这一行。

```bat
ssh-add "%USERPROFILE%\.ssh\id_rsa"
```

将 `YOUR_USER` 换成自己的集群用户名，测试下面的命令。`BatchMode=yes` 要求 SSH 在无人输入密码时也能完成连接。正常时会依次显示**你的集群用户名、`login01`、你的集群主目录**，随后回到 Windows。

```bat
ssh -i "%USERPROFILE%\.ssh\id_rsa" -o IdentitiesOnly=yes -o BatchMode=yes -p 60001 YOUR_USER@hpc.yuansuan.top "whoami && hostname && pwd"
```

如果出现 `Permission denied (publickey)`，核对用户名、`-i` 后面的私钥文件，以及刚才登记的公钥是否与它配对。设置了私钥口令的用户可用 `ssh-add -l` 查看代理是否已载入密钥。要手动进入集群终端，运行下面这行；用完输入 `exit` 返回 Windows。

```bat
ssh -i "%USERPROFILE%\.ssh\id_rsa" -o IdentitiesOnly=yes -p 60001 YOUR_USER@hpc.yuansuan.top
```

### 3. 在 DeepSeek Harness 连接集群，调用 yskill

**图 5｜请 Harness 从你的电脑测试 SSH。** 打开 DeepSeek 官方下载页，在 **DeepSeek Harness 桌面端**下选择 Windows 版，安装并打开。点击左侧「新会话」，选择自己的本地工作目录，然后像图中右上角一样，把集群用户名、主机和端口告诉助手。下面这段可以直接用，先替换 `YOUR_USER`。[DeepSeek Harness 官方下载](https://www.deepseek.com/zh/download/)

![实操图 5：DeepSeek Harness 新会话中，工作人员要求测试免密登录，助手检查本机 SSH 环境](assets/guides/ai-agent/05-harness-request-c958c868b015.png)

```text
请在我这台 Windows 电脑的 cmd 中执行下面的 OpenSSH 命令：
ssh -i "%USERPROFILE%\.ssh\id_rsa" -o IdentitiesOnly=yes -o BatchMode=yes -p 60001 YOUR_USER@hpc.yuansuan.top "whoami && hostname && pwd"
把远端用户名、主机名和目录告诉我。这一步只验证连接。
```

**图 6｜在测试结果里找 `publickey`。** 看图中绿色对勾旁的文字，工作人员这次连接全程使用了公钥认证。下方表格里的「端口连通性」只说明网络可达。把助手返回的用户名、主机名和目录与第 2 节的结果对上，才能确认它连到了你自己的集群账号。

![实操图 6：Harness 显示免密登录测试通过和包含 DNS、端口及本机密钥的检查表](assets/guides/ai-agent/06-harness-connection-40cb860ef82f.png)

**图 7｜把集群技能安装到 Windows 端的 Harness。** 在同一个对话框里贴入下面这段话。图中助手先读取仓库，找到发行包 `yskill.zip`，再确定本机 Harness 的技能目录。yskill 可以帮助助手查找鸢算科技的分区、软件环境和提交脚本。[yskill 官方仓库](https://github.com/gino981209/yskill)

![实操图 7：工作人员发送 yskill 仓库地址，Harness 查找发行包和用户技能目录](assets/guides/ai-agent/07-skill-request-44fef8d88645.png)

```text
请从 https://github.com/gino981209/yskill 的正式发行版，将 yskill 安装到当前 Windows 用户的 DeepSeek Harness 技能目录。安装后告诉我版本、安装位置，以及怎样在对话中调用。
```

**图 8｜确认技能已被 Harness 识别。** 在「安装结果」里看「完整性校验」「安装位置」和「发现状态」。图中记录的是工作人员当时安装的 v1.0.0，安装目录在 Windows 用户目录下的 `.dsh\skills\yskill`。在新消息里输入 `/`，从列表里选择 `yskill`；若列表尚未刷新，可另开一个会话再看。

![实操图 8：Harness 的安装结果列出 yskill 发行版本、校验结果、安装位置和发现状态](assets/guides/ai-agent/08-skill-installed-4448212852a5.png)

**图 9｜准备自己的 VASP 输入。** 通过 MobaXterm 登录集群，把自己有权使用的 `INCAR`、`KPOINTS`、`POSCAR`、`POTCAR` 放在同一个目录。图中左侧是远端文件浏览器，右侧是在集群执行 `ls` 后的结果，两边都能看到这四个文件。示例目录是 `~/test-ai`；如果你的目录叫别的名字，随后告诉助手时也要改。[集群登录与文件传输](login.md)

![实操图 9：MobaXterm 左侧文件浏览器和右侧终端均显示四个 VASP 输入文件](assets/guides/ai-agent/09-input-files-a06767536785.png)

```bash
cd ~/test-ai
pwd
ls
```

**图 10｜写清楚让助手测什么，再看它有没有把各组放在相同条件下。** 图中蓝色气泡写了用户类型、V100 资源、每组 5 个电子步、要比较的 `NSIM` 和 `KPAR`，以及输入目录。第一次做可以分两次委托。先发送下面的请求，看懂计划和预计核时后，再确认提交。套餐用户应改成自己的有效套餐分区和卡数。

![实操图 10：Harness 收到 VASP GPU 调参请求，发现各组能带数不同并固定 NBANDS 重测](assets/guides/ai-agent/10-benchmark-5613fc410686.png)

```text
/yskill 我是核时用户。请通过刚才验证的 SSH 连接，检查集群上我的 ~/test-ai。用 4 张 V100，每卡 1 个 MPI 进程，每组跑 5 个电子步，比较 KPAR 和 NSIM。只在测试副本里改参数，POTCAR 留在集群。先给我测试分组和预计核时，等我确认再通过 Slurm 提交。
```

图中首轮改变 `KPAR` 后，VASP 实际使用的能带数变成了 84、82、81。三组工作量不同，不能直接用时间选参数。工作人员这次把各组都固定为 `NBANDS=84`，每组重跑两次，再比较耗时。看自己的报告时也可以追问：“每组实际用了多少个电子步、k 点和能带？”

**图 11｜把建议与它适用的体系一起读。** 先看「建议」下面的条件：这次是 **32 个硅原子、45 个实际 k 点、`NBANDS=84`、4 张 V100**。在这个算例里，助手建议 `KPAR=4`，`NSIM=16` 或 `32`。往下看「卡数按目的选」：如果关心尽快结束，看耗时；如果关心核时开销，还要考虑用了多少张卡。换成自己的体系后，用自己的短测结果决定。

![实操图 11：Harness 给出该硅算例的参数建议，并解释怎样按耗时和核时选择卡数](assets/guides/ai-agent/11-recommendation-a21ad2ab7098.png)

## 第二部分：在集群上使用 Codex、cc-switch 和 herdr

以下命令在**集群登录节点**运行。已经用 MobaXterm 登录就直接打开终端；使用 Windows 命令提示符的用户，先用第一部分第 2 节的 SSH 命令登录。你可以直接从 Codex 开始；需要管理多个模型服务或保留运行现场时，再使用另外两个工具。

| 工具 | 什么时候用 |
|---|---|
| `codex` | 在当前算例目录和 AI 对话，让它检查输入、准备 Slurm 脚本、解释日志和整理结果 |
| `cc-switch` | 在自己的账号下配置或切换 Codex 使用的模型服务提供方 |
| `herdr` | 将终端和其中运行的 Codex 保留在登录节点，关闭 SSH 后再接回来 |

<span id="2-准备算例选择-gpt-62-astra"></span>

### 1. Codex：在算例目录开始第一次对话

```bash
mkdir -p ~/test-ai
cd ~/test-ai
pwd
ls
module load codex
codex --version
```

登录节点公共模块已提供 Codex CLI。已配置好个人模型服务的用户可以直接启动。首次通过 ChatGPT 账号使用时，可在登录节点执行下列命令：在自己电脑的浏览器打开终端给出的网址，输入一次性设备码并完成授权，然后在终端检查登录状态。使用其他服务提供方的用户按下一节配置。

```bash
codex login --device-auth
codex login status
```

在算例目录运行 `codex` 可以使用当前配置的模型。若自己的账号已开通 **GPT-6.2-Astra**，用下面这一行直接指定它。进入 Codex 后，在**对话框**输入 `/status` 查看当前模型，输入 `/model` 查看可选模型。集群上已提供 `yskill`，在 Codex 里用 **`$yskill`** 调用。[Codex CLI 官方参数](https://developers.openai.com/codex/cli/reference/)

```bash
codex -m gpt-6.2-astra
```

![模拟：在登录节点进入算例目录，启动 Codex 并核对模型](assets/science/codex-vasp-gpu/01-start-3ae2a64bedcc.png)

```text
$yskill 请先说明你当前所在的目录，再查看我的作业排队情况。列出作业号、分区、状态和 Slurm 报告的等待原因，用中文解释下一步我可以检查什么。
```

需要结束本次交互时，在 Codex 中输入 `/exit`。以后回到同一目录，运行下面的命令可从列表选择已有对话。它适合接着看历史讨论；如果希望助手在 SSH 断开期间仍继续当前操作，请按第 3 节先启动 herdr。

```bash
cd ~/test-ai
module load codex
codex resume
```

### 2. cc-switch：查看和切换自己的模型服务

例如，你平时登录官方账号，也有课题组提供的兼容模型服务。用 cc-switch 保存两套配置，就能在新开 Codex 前选好要使用的服务。只有一个服务且 Codex 已正常工作，可以直接进入下一节。

```bash
module load cc-switch
cc-switch --version
cc-switch -a codex provider list
```

`-a codex` 表示本次管理 Codex 的配置。列表里的 **ID** 用于命令行切换。集群当前版本的干净配置会列出 `codex-official`（OpenAI Official）。使用自己的官方账号时，可以这样选择并确认：

```bash
cc-switch -a codex provider switch codex-official
cc-switch -a codex provider current
```

要添加课题组的服务，在终端运行下面一行进入交互界面。进入服务提供方列表，选择新增，根据课题组提供的信息填写名称、服务地址、凭据和模型标识，保存后回到列表查看这条配置的 ID。凭据只填在本人的配置界面，分享截图前遮住密钥。

```bash
cc-switch -a codex
```

离开交互界面，按列表返回的**实际 ID** 替换下面的 `YOUR_PROVIDER_ID`。完成切换后新开 Codex，输入 `/status` 核对。cc-switch 选择的是服务提供方；实际可选模型取决于该服务和账号权限。

```bash
cc-switch -a codex provider list
cc-switch -a codex provider switch YOUR_PROVIDER_ID
cc-switch -a codex provider current
module load codex
codex
```

### 3. herdr：关掉 SSH，稍后接回同一个终端

例如，你要让 Codex 等待一组短作业、读取输出并整理表格，但自己的电脑需要下线。先在 **login01 的普通终端**创建一个容易记住的命名会话：

```bash
cd ~/test-ai
module load herdr codex
herdr --session vasp-study
```

进入 herdr 后，按首次引导打开工作区，点击里面的终端，在**这个终端里**启动 Codex。已经在别处打开的 Codex 不会自动移进新会话。

```bash
cd ~/test-ai
module load codex
codex -m gpt-6.2-astra
```

要离开而保留现场，按 **Ctrl+B**，松开两个键，再按 **Q 键（小写 q）**。看到外层 shell 提示符后，就可以关闭 SSH。下次登录**同一台登录节点、同一个集群用户**后，执行：

```bash
module load herdr
herdr session list
herdr session attach vasp-study
```

接回后可直接看原终端的进度；如果 Codex 正等待操作确认，需要你继续回答。已经由 `sbatch` 成功提交的作业由 Slurm 独立管理，关闭 SSH 后仍可排队和运行，另开终端用 `squeue -u "$USER"` 查询即可。[herdr 会话说明](https://herdr.dev/tui/docs/persistence-remote/)

### 4. 实例：让 Codex 比较 VASP GPU 加速参数

下面的 Codex 终端图是模拟演示。短测数据来自第一部分工作人员使用 DeepSeek Harness 的原案例。两种助手可以执行相同的 Slurm 工作流。

先在算例目录运行 `yskit status` 查看用户类型和资源。如果是核时用户，本例选择 `gpu-8v100-16g-hs`；套餐用户需选择有效套餐对应的分区、型号和卡数。在 `yskit` 中依次选择 **VASP → 6.6.1 → 复制 Slurm 脚本 → 用户类型 → 普通版 → V100**，再用 `cat` 阅读自己将要使用的完整模板。

```bash
cd ~/test-ai
yskit status
yskit
cat sub_vasp.6.6.1_v100.sh
```

核时 V100 模板默认一张卡。若用四卡，在**测试副本**里将 `#SBATCH --ntasks=1` 改成 `#SBATCH --ntasks=4`，同时把 `#SBATCH --gres=gpu:v100-16g:1` 改成 `#SBATCH --gres=gpu:v100-16g:4`，保留模板的模块和启动命令。手工修改用 `vim sub_vasp.6.6.1_v100.sh`，按 `i` 编辑，按 `Esc` 后输入 `:wq` 并回车保存。

<span id="3-先让-codex-列计划"></span>

**先让 Codex 给出可检查的计划：**

```text
$yskill 我是核时用户。请用当前目录的常规静态自洽 VASP 输入，在测试副本里用 4 张 V100 16 GB、每卡 1 个 MPI 进程，比较 KPAR 和 NSIM。原输入保留，POTCAR 仅在集群本地使用。
从已有 OUTCAR 读取实际 NKPTS 和 NBANDS。没有输出就先列一个基线方案。各组保持相同结构、精度、起始电荷和波函数，用相同的 5 个电子步比较。请列表说明每组参数、卡数、重复次数和预计核时，等我确认后再通过 Slurm 逐组提交。
```

![模拟：Codex 收到试算要求，先核对输入与候选参数](assets/science/codex-vasp-gpu/02-prompt-5b0e205a4fa0.png)

<span id="4-核对脚本再提交作业"></span>

核对计划时看三点：四卡对应四个 MPI 进程；`KPAR` 能整除进程数且不超过实际 k 点数；Γ 单点固定 `KPAR=1`。多 k 点时可先固定 `NSIM=32` 比较合法的 `KPAR`，再对较快的组合比较 `NSIM=8、16、32、64`。五步短测只用于测速，正式计算恢复原收敛设置。核时 V100 每卡每小时 32 核时，四卡运行 10 分钟约消耗 21.33 核时。[账号类型与计算资源](cluster-usage-guide.md)

```text
确认首轮。请每组使用独立目录，每次只跑一组。记录目录和实际作业号，完成后检查 OSZICAR 和 OUTCAR。把电子步数、实际 NBANDS、五步 LOOP 实耗之和与程序总耗时分列到 results.csv。若条件不一致或作业失败，请注明原因。
```

![模拟：核对四卡资源，授权首轮 Slurm 作业](assets/science/codex-vasp-gpu/03-submit-ed657973833b.png)

<span id="5-读结果选出值得复测的组合"></span>

在另一个 SSH 终端独立查看进度。`squeue` 中 `PD` 表示排队、`R` 表示运行。作业结束后，用实际作业号替换 `12345`，并切换到助手报告的实际子目录：

```bash
squeue -u "$USER"
sacct -j 12345 --format=JobID,State,ExitCode,Elapsed
cd ~/test-ai/k1-s32
cat OSZICAR
less OUTCAR
```

在 `less` 中输入 `/NKPTS` 核对实际 k 点数和附近的 `NBANDS`，`/LOOP:` 找单个电子步的实耗，按 `G` 看末尾的总用时，按 `q` 退出。可以继续对助手说：“对相同条件下的重复测试取中位数，横轴用 NSIM，纵轴用五步耗时（秒），每种 KPAR 画一条线；输出 timing.png，并告诉我哪些候选值得复测。”

![模拟：用 Codex 解读已有硅算例的短测结果](assets/science/codex-vasp-gpu/04-results-0ff9c60f4f67.png)

原案例固定 `NBANDS=84` 后，四卡 V100、`NSIM=32`、每组重复两次，`KPAR=1、2、4` 的短测用时中位数分别是 **25.9、23.1、21.2 秒**。原记录未注明具体计时字段。该体系随后在 `KPAR=4` 下比较 NSIM，16 和 32 接近。自己的体系应按自己的复测结果选择。[不同体系的 VASP GPU 参数实测](https://yuansuan.top/docs/vasp-gpu-parameters/)

[下载本篇 VASP 实例材料：提问模板、四卡脚本和原案例计时表](https://yuansuan.top/assets/downloads/document-examples/codex-vasp-gpu-tuning/codex-vasp-gpu-tuning-a633fbbbc4ed.zip)
