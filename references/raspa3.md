# RASPA3 与 raspalib

鸢算集群的 `raspa3/3.1.0` 同时提供命令行 `raspa3`、Python 3.12 接口 `raspalib`，并设置 `RASPA_DIR`。登录节点可查看示例和版本，计算通过 Slurm 提交。

## 从集群的 MFI 甲烷吸附示例开始

在自己的工作目录中执行以下命令。已有自己的输入时，直接进入含 `simulation.json`、所需 CIF、分子定义和力场的目录。

```bash
module load raspa3/3.1.0
python -c 'import raspalib; print(raspalib.__version__)'
cp -r /public/software/raspa3/examples/methane-mfi-short .
cd methane-mfi-short
cat simulation.json
yskit
```

在 yskit 依次选择「分子动力学模拟 → RASPA3 → 3.1.0 → 复制 Slurm 脚本」，按自己的用户类型复制，回到终端后提交。脚本会加载模块，读取作业目录里的 `simulation.json`。

```bash
cat sub_raspa3_cpu.sh
sbatch sub_raspa3_cpu.sh
squeue -u "$USER"
```

核时用户和套餐用户都走 `cpu-8173m`，从账户余额按整节点扣核时。模板默认一个进程、一个 CPU 线程。算吸附等温线时用 `vim simulation.json` 修改 `Systems` 中的 `ExternalPressure`（Pa），各压力点用独立目录。若要提高整节点利用率，可在同一分配内并发多个独立压力点，让每个进程在自己的目录运行。

## 检查结果

本例为 300 K、100000 Pa。文本报告末尾应有 `Simulation finished!`，JSON 中 `properties.averageLoadings.methane.mean` 给出平均绝对吸附量。下列命令在完成的示例目录执行。

```bash
less output/output_300_1e+05.s0.txt
python - <<'PY'
import json
from pathlib import Path

result = json.loads(Path("output/output_300_1e+05.s0.json").read_text())
loading = result["properties"]["averageLoadings"]["methane"]["mean"]
print(loading["[mol/kg-framework]"], "mol/kg")
PY
```

短例用 100 个初始化循环和 300 个生产循环验证提交流程，正式计算要结合分块误差确定采样长度。集群已在计算节点的 CPU 上跑通此例；P100、V100 加速和跨节点并行尚未实测。更多同版本输入位于 `$RASPA_DIR/examples`，公共说明在 `/public/software/raspa3/README.md`。

## CPU 线程对照

2026-12-12 在同一台 8173M 上，将上述 MFI 甲烷例子改成 300 次初始化和 3000 次生产循环。改变模板的 `--cpus-per-task`，每组跑两次，包含程序启动。1 线程用时 5.07、4.99 秒，4 线程 5.00、5.01 秒，56 线程 5.05、5.03 秒。这个单系统输入没有明显提速，维持单线程。多系统或其他算法还应核对 `simulation.json` 中的 `ThreadingType`、`NumberOfThreads` 和该算法实际支持的并行方式。
