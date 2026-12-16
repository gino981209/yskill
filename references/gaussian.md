# Gaussian 16 C.01 的个人 CPU 模板与临时空间

先在 yskit 选择 Gaussian → 安装到个人目录，在当前目录复制 CPU 模板。作业以 sbatch sub_gaussian_8173m.sh 自己的输入.gjf 提交。当前运行器限定单节点、1 task、56 CPU，每一个 Link1 段都需显式 %NProcShared=56 与 %Mem（以 180G 模板为例可用 160GB，留出开销）。保持 %Chk 所需的结果持久化，临时积分文件用节点本地 scratch，避免在输入里指定 %RWF、%Int 或 %D2E。

比同方法、同基组、同几何的 Elapsed time、收敛和 Normal termination。历史 GPU/28 线程数据用于理解方法与规模，不能直接复制到当前公开模板。[Gaussian 实测及个人模板](https://yuansuan.top/docs/compute-bench-gaussian/)

## Gaussian 的临时文件与续算

默认模板使用节点 /tmp 上的作业专属目录，建议在输入开头写 `%Chk=文件名.chk`，把检查点保存在提交目录。

启动前和运行中检查临时盘，运行期间每 2 秒检查一次。可用空间降至 30 GiB 时警告一次，剩余不超过 20 GiB 时拒绝启动或停止本次计算。作业正常结束、报错或取消均尝试清理自己的临时目录。强制中断遗留的新版目录由 CPU 节点定时复查，首次确认空闲满 30 分钟后才可能回收。请勿将需要续算的文件放到临时目录。

如果出现本地盘空间不足，请向技术支持提供作业号和节点名。不要清空 /tmp。预留线是定期检查的停止条件，无法限制一次性大写入。

## 本地盘不够时

在独立的算例目录运行 `yskit`，选择「量子化学计算 → Gaussian → 16-C.01 → 复制 Slurm 脚本 → 用户类型 → 8173m → 共享临时盘」。确认个人版已安装，输入文件中用 %Chk 保存检查点。

```bash
cat sub_gaussian_8173m_shared.sh
vim sub_gaussian_8173m_shared.sh
sbatch sub_gaussian_8173m_shared.sh water.gjf
squeue -u "$USER"
```

将 water.gjf 换为自己的输入。保留 `#SBATCH --licenses=public_scratch@data:1` 和 `--shared-scratch`，不能只改路径。与四个 Materials Studio 模块[共用一个名额](materials-studio.md#本地和共享临时盘)。Licenses 表示等待名额。已有作业无法中途切换。
