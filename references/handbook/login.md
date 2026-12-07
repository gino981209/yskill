# 集群登录与文件传输

[官网原文](https://yuansuan.top/docs/login/) · [技术支持](index.md#技术支持)


在 Windows 上，MobaXterm 可以用同一个 SSH 会话登录集群、上传输入文件和下载结果。下面从一台尚未安装客户端的电脑开始，最后用一个小文本文件试一次双向传输。

## 1. 准备连接信息

| MobaXterm 中的字段 | 填写内容 |
| --- | --- |
| Remote host（远程主机） | `hpc.yuansuan.top` |
| Port（SSH 端口） | `60001` |
| Username（用户名） | 开通集群时收到的个人用户名 |
| Password（密码） | 连接后输入自己的集群密码 |

成功连接后会进入登录节点 `login01`。在这里准备数据、管理文件和提交作业；正式计算通过 Slurm 提交到计算节点。自己的共享家目录在登录节点和计算节点上都能访问。

![个人电脑连接登录节点，通过 Slurm 提交计算，输入和结果存放在共享目录。](assets/guides/login/cluster-overview-cc05e052732e.png)

## 2. 使用浏览器门户

也可以打开鸢算科技官网，点击右上角 **用户门户**。登录后进入 Web Shell 即可使用命令行，进入文件管理即可上传或下载。门户各个界面的图文说明见[《HPC 门户操作指南》](hpc-login.md)。

## 3. Windows 上安装 MobaXterm

1. 打开 [MobaXterm 官方下载页](https://mobaxterm.mobatek.net/download.html)。下面以 Home Edition 为例，在对应栏目选择 **Download now**。

![官方下载页中 Home Edition 下方的下载按钮。](assets/guides/login/01-download-286f638e1712.jpg)

2. 选择 **Installer edition**，浏览器会下载一个 ZIP 压缩包。

![右侧绿色按钮为 Installer edition 安装版。](assets/guides/login/02-installer-edition-ea2a19987b32.jpg)

3. **先完整解压，再安装。** 在 Windows 的“下载”文件夹中，右键点击 ZIP，选择 **全部提取**（或 **全部解压缩**），然后打开解压后的文件夹。把安装程序和同目录的 `MobaXterm_installer.dat` 保存在一起，双击类型为 **Windows Installer 安装程序** 的文件（扩展名为 `.msi`）。Windows 隐藏扩展名时，可以看“类型”列来区分这两个文件。

![完整解压后，同一目录内有 DAT 数据文件和 Windows Installer 安装程序；箭头指向应双击的安装程序。](assets/guides/login/03-extracted-files-9285633573bf.jpg)

4. 安装向导中点击 **Next**，阅读并接受许可条款，再点击 **Next**。选择安装位置后点击 **Install**，完成时点击 **Finish**。如果提示找不到 `MobaXterm_installer.dat`，退出向导，重新完整解压 ZIP，再从解压目录启动安装。

![安装向导完成页面，点击 Finish 退出。](assets/guides/login/04-finish-f6976e423d5e.jpg)

## 4. 用 MobaXterm 登录集群和传输文件

### 创建 SSH 会话

打开 MobaXterm，点击左上角的 **Session**，在弹出的会话类型窗口中选择 **SSH**。

![MobaXterm 主窗口左上角的 Session 入口。](assets/guides/login/05-session-cf62e4790dd6.jpg)

![在会话类型窗口中选择 SSH。](assets/guides/login/06-ssh-c767f94ee409.jpg)

在 **Remote host** 填 `hpc.yuansuan.top`，在 **Username** 填自己的集群用户名，在 **Port** 填 `60001`。如果界面出现 **Specify username**，先勾选再输入。

![SSH 会话中远程主机、用户名和端口的位置。](assets/guides/login/07-connection-af3324231a42.jpg)

打开 **Advanced SSH settings**。要与本页截图一致，可在 **SSH-browser type** 选择 **SCP (normal speed)**，勾选 **Try to follow SSH path in browser**，然后点击 **OK**。这样连接后，左侧会出现远端文件栏。

![高级 SSH 设置中的 SCP 文件浏览模式、跟随终端目录选项和 OK 按钮。](assets/guides/login/08-browser-settings-f70cc29b874a.jpg)

### 首次连接和输入密码

第一次连接时，MobaXterm 会询问是否信任这台服务器。点击 **More info…** 查看主机密钥指纹，与技术支持提供的信息核对一致后，再点击 **Accept**。如果以前连接过，现在提示指纹已变，请先向技术支持确认。

![首次连接确认框，More info 可查看详细信息，核对后再点 Accept。](assets/guides/login/09-host-key-3d92bef8fa9f.jpg)

终端出现 `password:` 后，输入自己的集群密码，按 **Enter**。输入时屏幕上不会出现字符或星号，这是正常现象。如果随后询问是否保存密码，在共用电脑上选 **No**。下次连接可以直接双击左侧 **User sessions** 里的已保存会话。

登录成功后，右侧是集群终端，左侧 **SSH browser** 是集群上的目录。先在右侧执行以下命令，第一行应显示 `login01`，第二行显示自己的用户名，第三行显示当前目录。

```bash
hostname
whoami
pwd
```

![登录成功后的界面，左侧是集群文件浏览器，右侧显示 login01 登录提示。](assets/guides/login/10-remote-browser-f9007fe956a4.jpg)

### 从电脑上传到集群

1. 在自己的 Windows 电脑上打开用于上传文件的文件夹，在地址栏输入 `powershell` 并回车。在打开的窗口运行 `Set-Content -Path hello.txt -Value "Hello HPC" -Encoding ascii`，即可在这个文件夹生成演示文件。
2. 在 MobaXterm **右侧终端**创建演示目录并进入。

```bash
mkdir -p ~/project/transfer-demo
cd ~/project/transfer-demo
pwd
```

3. 在**左侧远程文件栏**确认路径与 `pwd` 输出一致。如果文件栏未跟随，直接把输出的完整路径粘贴到它的地址栏并按 **Enter**。
4. 点击文件栏工具栏的**向上箭头（上传）**，在 Windows 文件选择框中选中电脑上的 `hello.txt` 并确认。传完后刷新左侧列表，在右侧终端执行以下命令。看到文件名和刚写入的 `Hello HPC`，就说明文件已到集群。

![远端文件栏工具栏，从左数第二个按钮是下载的向下箭头，第三个是上传的向上箭头。](assets/guides/login/11-transfer-buttons-4fc9dd48615e.jpg)

```bash
ls -lh hello.txt
cat hello.txt
```

### 从集群下载到电脑

在左侧文件栏**先选中**远端的 `hello.txt`，再点击**向下箭头（下载）**。在弹出的窗口中选择电脑上的目标文件夹，例如新建一个“集群下载”文件夹。传输完成后，用 Windows 文件资源管理器打开这个文件夹，双击 `hello.txt`，就能看到从集群取回的内容。下载实际作业结果时，在左侧进入对应的作业目录，按相同步骤选择输出文件即可。

## 5. Linux、macOS或命令行方式

以下命令在**自己的电脑**执行，先将`PORT`、`USERNAME`、`LOGIN_HOST`替换为实际开通信息：

```bash
ssh -p PORT USERNAME@LOGIN_HOST
scp -P PORT -r ./case01 USERNAME@LOGIN_HOST:~/
scp -P PORT USERNAME@LOGIN_HOST:~/case01/OUTCAR ./
```

SSH端口参数是小写`-p`，SCP是大写`-P`。大量文件也可使用SFTP客户端；POTCAR和波函数等大文件按实际计算需求传输，不必每次查看结果都下载整个目录。

## 6. 登录后整理自己的工作目录

```bash
whoami
pwd
id
mkdir -p ~/project/case01
cd ~/project/case01
```

用户家目录通常为`/public/home/用户名`，用`$HOME`或`~`访问。公共软件和公共模板用于读取与复制，计算结果写在自己的项目目录。


### 常用目录

| 用途 | 路径 |
| --- | --- |
| 用户家目录 | `$HOME`，通常为 `/public/home/<用户名>` |
| 科学软件 | `/public/software` |
| 编译器、CUDA、Conda 等工具 | `/public/toolkit` |
| 公共模块 | `/public/modulefiles` |
| 公共 Slurm 脚本 | `/public/slurm_scripts` |

在自己的项目目录保存输入、脚本和输出。公共软件环境由管理员维护；需要额外 Python 包时，先确认是否应建立个人环境。

### 每个算例用独立目录

每次独立计算使用独立目录。同一目录同时提交两个会写同名输出的任务，会互相覆盖文件。

```
project/
├── README.md             # 体系、目的、软件版本、参数与作业编号
├── inputs-original/      # 原始输入副本
├── relax/                # 结构优化
├── scf/                  # 静态自洽
├── analysis/             # 后处理
└── benchmark/            # 同一输入的不同并行配置
```

这只是用户目录的组织示例，不要求固定名称。推荐在每个算例目录保留实际提交的脚本、输入文件和 `%j.out`，并记录最终使用的程序版本与路径。续算前确认旧作业已结束，识别软件所需的检查点；不要把“重新提交脚本”当成所有软件通用的续算操作。

公共 `/public/software` 和 `/public/toolkit` 存放程序，计算输出请写入自己的项目目录。重要结果请另存副本；如需临时高速存储、备份服务或数据保留安排，请在计算前联系管理员确认。

## 7. 连接与传输问题

- 连接失败：核对开通地址、端口和本地网络，不以内部节点名替代公网入口。
- 认证失败：确认账号密码，避免连续试错；必要时联系管理员。
- 上传或保存失败：检查目标路径、个人配额和权限，确认文件是否已存在。
- 网络中断：先检查已完成的文件，再重试或续传，避免重复覆盖。

默认每用户免费500G，实际配额以门户显示为准；重要结果自行另存副本。关闭SSH或浏览器不会取消已提交的批作业。输入准备好后进入[作业提交与排错](manage-work.md)。
