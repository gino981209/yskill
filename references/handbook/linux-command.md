# Linux常用基础命令

[官网原文](https://yuansuan.top/docs/linux-command/) · [技术支持](index.md#技术支持)


登录鸢算科技 HPC 集群后，先学会三件事：知道**自己在哪个目录**，知道**命令会改哪个文件**，知道**去哪里看输出**。下面用同一个小算例练习。打开门户 Web Shell 或用 SSH 登录，在同一个终端按顺序操作即可。练习使用自己创建的文本文件，在登录节点就能完成。

## 1. 看懂提示符，确认现在的位置

例如，终端显示 `demo@login01:~/work$`，表示用户 `demo` 登录在 `login01`，当前目录是家目录下的 `work`。`$` 是普通用户的提示符。如果前面还有 `(base)`，表示当前启用了 Conda 的 base 环境。复制本文命令时，从命令名开始复制，按回车执行。

```bash
whoami
hostname -s
pwd
printf '%s\n' "$HOME"
```

`pwd` 显示**当前工作目录**，`$HOME` 是**自己的家目录**。例如，用户 `demo` 的家目录可能是 `/public/home/demo`。路径以 `/` 开头时从系统根目录算起；以 `./` 开头时从当前位置算起；`..` 表示上一级，`~` 表示自己的家目录。Linux 区分大小写，`POSCAR` 和 `poscar` 是两个文件名。

## 2. 新建练习目录，学会 cd 和 ls

<span id="切换路径命令-cd"></span><span id="1-cd用法"></span>

以下命令在家目录创建一个名字带随机后缀的新目录，每次从头练习都能拿到空目录。`work` 是本次终端里保存路径的变量。记下 `pwd` 的输出，下次登录时可以直接 `cd` 到这个完整路径。

```bash
work=$(mktemp -d "$HOME/linux-practice.XXXXXX")
cd "$work"
pwd
mkdir -p case01/input case01/logs
cd case01/input
pwd
cd ..
pwd
cd -
pwd
cd "$work"
```

从 `case01/input` 执行 `cd ..` 会回到 `case01`；紧接着执行 `cd -` 会回到刚才的 `case01/input`。单独输入 `cd` 可以回家目录。路径含空格时用双引号括住，例如 `cd "$work"`。

<span id="查看文件名命令-ls"></span><span id="1-ls命令"></span><span id="2-a参数"></span><span id="3-l参数"></span>

```bash
touch case01/.practice
ls case01
ls -a case01
ls -lh case01
ls -lah case01
```

| 命令 | 在练习目录里看什么 |
| --- | --- |
| `ls` | 列出普通文件和子目录。第一次应看到 `input`、`logs` |
| `ls -a` | 同时列出点开头的隐藏文件，包括刚创建的 `.practice`；`.` 和 `..` 分别指当前目录和上一级 |
| `ls -lh` | 长格式显示类型及权限、硬链接数、所有者、所属组、大小、修改时间和名称。`-h` 让大小显示为 K、M、G 等单位 |
| `ls -lah` | 同时查看隐藏文件、权限及大小。进入目录后看起来“什么都没有”时可以用它检查 |

权限栏首字符 `d` 表示目录，`-` 表示普通文件，`l` 表示软链接。后面每三位依次对应所有者、所属组和其他人。例如 `-rw-r-----` 表示普通文件，所有者可读写、同组可读、其他人没有权限。目录的 `x` 权限决定能否进入它。

## 3. 写一个输入文件，复制出第二个算例

下面给算例写两行练习参数。`cat` 和 `EOF` 之间的文字是文件内容，最后一行 `EOF` 要单独占一行。运行 `cat 文件名` 可立即读回检查。

```bash
cd "$work"
cat > case01/input/settings.txt <<'EOF'
system = silicon
steps = 20
EOF
cat case01/input/settings.txt
cp -r case01 case02
cp -i case02/input/settings.txt case02/input/settings.before
sed 's/^steps = 20$/steps = 40/' case02/input/settings.before > case02/input/settings.txt
diff -u case02/input/settings.before case02/input/settings.txt
```

`cp -r` 连同子目录一起复制，`cp -i` 在目标已存在时询问是否覆盖。`diff` 的输出里，`-steps = 20` 是原来的行，`+steps = 40` 是新行；发现差异时它返回状态码 1。现在两个算例可以各自保留输入和日志。

要手动修改文件，在终端输入 `vim case02/input/settings.txt`，按 `i` 进入编辑模式。改好后按 `Esc`，输入 `:wq` 并回车保存退出。如果改错了，想放弃本次修改，按 `Esc`，输入 `:q!` 并回车。回到提示符后用 `cat case02/input/settings.txt` 确认。命令中的 `>` 会新建或覆盖右侧文件，`>>` 会追加。用 `sed` 生成新内容时，请给输出使用不同于输入的路径。

## 4. 找文件、读日志、定位第一处错误

先写一份短日志。这里的 REVIEW 和 ERROR 行是特意放进练习文件的示例文字。

```bash
cd "$work"
cat > case01/logs/run.log <<'EOF'
START case01
STEP 1 energy=-10.2
STEP 2 energy=-10.4
REVIEW check input
ERROR missing potential file
EOF
printf '%s\n' 'END case01' >> case01/logs/run.log
find . -type f -name 'settings*.txt' | sort
head -n 2 case01/logs/run.log
tail -n 2 case01/logs/run.log
grep -n -i -C 1 'error' case01/logs/run.log
```

`find` 按**文件名**搜索；给 `'settings*.txt'` 加引号，可以把通配符原样交给 `find`。`grep` 按**文件内容**搜索，`-n` 显示行号，`-i` 忽略大小写，`-C 1` 同时显示前后各一行。最后一条命令应显示：

```text
4-REVIEW check input
5:ERROR missing potential file
6-END case01
```

读几十 MB 的真实输出时，先看结尾或按关键词定位。以下命令根据需要单独运行：

| 想做什么 | 在本练习中的操作 |
| --- | --- |
| 分页看长文件 | 输入 `less case01/logs/run.log`。空格翻页，输入 `/ERROR` 后回车可搜索，`n` 查下一处，`q` 退出 |
| 看作业有没有新输出 | 输入 `tail -f case01/logs/run.log`，有新行就会显示。按 **Ctrl+C** 停止查看，已经提交的 Slurm 作业会继续运行 |
| 从多份日志中找错误 | 输入 `grep -rin --include='*.log' 'error' case01 case02`，结果会标出文件名和行号 |
| 统计步数 | 输入 `grep '^STEP ' case01/logs/run.log \| wc -l`。管道把前一个命令找到的行交给后一个命令计数，本例结果是 `2` |

## 5. 运行小脚本，理解执行权限

下面写一个只读取练习日志的脚本。可以把常用的后处理命令按这种方式保存在自己的算例目录。

```bash
cd "$work"
cat > count-steps.sh <<'EOF'
#!/usr/bin/env bash
grep -c '^STEP ' "$1"
EOF
bash -n count-steps.sh
bash count-steps.sh case01/logs/run.log
chmod u+x count-steps.sh
./count-steps.sh case01/logs/run.log
```

`"$1"` 代表脚本收到的第一个参数，这里是日志路径。两次运行都会输出 `2`。`bash -n` 只检查脚本语法；`chmod u+x` 给文件所有者增加执行权限；`./` 指定运行当前目录里的脚本。正式计算用 `yskit` 复制相应软件模板，再用 `sbatch` 提交到计算节点。[yskit使用指南](yskit-guide.md) · [slurm使用指南](manage-work.md)

## 6. 查看空间、打包和解包

```bash
cd "$work"
du -sh case01 case02
du -ah case01 | sort -h | tail -n 5
tar -czf case01.tar.gz case01
tar -tzf case01.tar.gz
mkdir -p restored
tar -xzf case01.tar.gz -C restored
diff -r case01 restored/case01
```

`du -sh` 汇总指定目录使用的空间，第二条命令把练习目录里的文件和子目录按大小排序。`tar -czf` 创建压缩包，`-tzf` 先查看包内路径，`-xzf` 解包，`-C restored` 把内容放进指定目录。最后的 `diff -r` 逐层比较文件内容，在本例中没有输出表示内容一致。

想知道**自己还能写入多少数据**，在登录节点执行 `yskit`，选择「查询本人账户状态」，查看存储栏的已用量、配额和剩余空间。`df -h .` 显示当前目录所在文件系统的容量，个人配额请以账户查询为准。大目录先从自己的算例子目录查起。

## 7. 改名、删除和常见报错

```bash
cd "$work"
mv -i case02/input/settings.before case02/input/settings.bak
ls -l case02/input
rm -i case02/input/settings.bak
```

`mv` 用于改名或移动。最后一条命令会询问是否删除这个练习备份，确认文件名后输入 `y` 再按回车。终端删除的文件通常不会进入回收站。删除整批文件前，用同样的路径和匹配条件先列出文件；空目录可以用 `rmdir 目录名` 删除。

| 终端现象 | 先怎么查 |
| --- | --- |
| `No such file or directory` | 用 `pwd` 确认位置，再用 `ls -la` 核对文件名和大小写。输入前几个字符后按 **Tab** 可以补全 |
| `Permission denied` | 用 `ls -l 脚本名` 看执行位，用 `ls -ld 目录名` 看目录权限；自己的 Bash 脚本可按第 5 节处理 |
| 脚本报 `/bin/bash^M: bad interpreter` | Windows 换行符可能混进了脚本。先用 `file 脚本名` 查看，若显示 CRLF，将自己的脚本备份后用 `dos2unix 脚本名` 转换 |
| `Disk quota exceeded` | 打开 `yskit`，选择「查询本人账户状态」 查个人剩余配额，再用 `du -sh` 定位自己占用较大的算例 |
| 忘记命令参数 | 如需查看 `ls` 的参数，输入 `ls --help` 或 `man ls`；在手册中按 `q` 退出。按 **↑** 可调出上一条命令 |

完成后，练习目录中有两个独立算例、一份可以搜索的日志、一个后处理脚本，以及已解包并比较过的备份。以后准备真实作业时，可以沿用“一个算例一个目录”的做法，把它的输入、脚本和输出放在一起。
